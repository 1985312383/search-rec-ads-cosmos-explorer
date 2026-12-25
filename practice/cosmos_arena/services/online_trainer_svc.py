"""
[Microservice 5 · :50055] OnlineTrainerService
Drives the 60-second Online Incremental Learning & Zero-Downtime Double-Buffer Hot-Swap Loop:
  1. Periodically (every 60s) or on manual UI trigger, pulls fresh positive/negative user feedback
     + historical anti-forgetting experience replay samples from FeatureStoreService (:50051) via gRPC;
  2. Runs incremental gradient updates on Torch-RecHub's DSSM, HSTU, DIN, and ESMM in a background worker thread;
  3. Persists versioned snapshot `artifacts/v{N}/` and sends `HotSwap` gRPC commands to Recall (:50052) & Ranking (:50053);
  4. Notifies connected Web Cockpit SSE listeners so the UI immediately highlights newly promoted recommendations!
"""

from __future__ import annotations

import asyncio
from datetime import datetime
import time
from typing import Callable, List, Optional

import grpc

from common.config import (
    FEATURE_STORE_PORT,
    HOST,
    INCREMENTAL_INTERVAL_SEC,
    ONLINE_TRAINER_PORT,
    RANKING_PORT,
    RECALL_PORT,
)
from common.feature_registry import (
    RankingArtifactBundle,
    RecallArtifactBundle,
    TorchRecHubEngineManager,
)
from proto import cosmos_mesh_pb2 as pb
from proto import cosmos_mesh_pb2_grpc as pb_grpc


class OnlineTrainerServicer(pb_grpc.OnlineTrainerServiceServicer):
    def __init__(
        self,
        engine_mgr: TorchRecHubEngineManager,
        calib_records: List[dict],
        init_recall: RecallArtifactBundle,
        init_ranking: RankingArtifactBundle,
        interval_sec: int = INCREMENTAL_INTERVAL_SEC,
        on_hotswap_event: Optional[Callable[[dict], None]] = None,
    ):
        self.engine_mgr = engine_mgr
        self.calib_records = calib_records
        self.current_recall = init_recall
        self.current_ranking = init_ranking
        self.version_num = 1
        self.interval_sec = interval_sec
        self.next_tick_ts = time.time() + self.interval_sec
        self.history: List[pb.TrainHistoryEntry] = []
        self._train_lock = asyncio.Lock()
        self._ticker_task: Optional[asyncio.Task] = None
        self.on_hotswap_event = on_hotswap_event

    def start_background_ticker(self) -> None:
        if self._ticker_task is None:
            self._ticker_task = asyncio.create_task(self._ticker_loop())

    async def stop_background_ticker(self) -> None:
        if self._ticker_task:
            self._ticker_task.cancel()
            try:
                await self._ticker_task
            except asyncio.CancelledError:
                pass

    async def _ticker_loop(self) -> None:
        while True:
            now = time.time()
            sleep_for = max(1.0, self.next_tick_ts - now)
            await asyncio.sleep(min(sleep_for, 1.0))
            if time.time() >= self.next_tick_ts:
                self.next_tick_ts = time.time() + self.interval_sec
                # Check if there are pending real-time interactions before auto-training
                pending = await self._query_pending_samples()
                if pending > 0:
                    await self._execute_incremental_round(trigger_source="auto_60s_ticker")

    async def _query_pending_samples(self) -> int:
        try:
            async with grpc.aio.insecure_channel(f"{HOST}:{FEATURE_STORE_PORT}") as ch:
                stub = pb_grpc.FeatureStoreServiceStub(ch)
                stats = await stub.GetStoreStats(pb.EmptyMsg())
                return stats.pending_realtime_samples
        except Exception:
            return 0

    async def _execute_incremental_round(self, trigger_source: str) -> pb.TrainStatusResponse:
        async with self._train_lock:
            t0 = time.perf_counter()
            async with grpc.aio.insecure_channel(f"{HOST}:{FEATURE_STORE_PORT}") as fs_ch:
                fs_stub = pb_grpc.FeatureStoreServiceStub(fs_ch)
                batch_proto = await fs_stub.FetchIncrementalBatch(
                    pb.BatchPullRequest(max_new_samples=256, replay_ratio=3)
                )

            new_total = batch_proto.new_positive_count + batch_proto.new_negative_count
            if new_total == 0 and trigger_source == "auto_60s_ticker":
                return self._build_status(triggered=False, pending=0, msg="本周期无新增用户交互，保持当前模型版本待命")

            mixed_records = [
                {
                    "user_id": s.user_id,
                    "age_bucket": s.age_bucket,
                    "city_tier": s.city_tier,
                    "device_os": s.device_os,
                    "target_item_id": s.target_item_id,
                    "target_cate_id": s.target_cate_id,
                    "norm_price": s.norm_price,
                    "hist_item_ids": list(s.hist_item_ids),
                    "hist_cate_ids": list(s.hist_cate_ids),
                    "click_label": float(s.click_label),
                    "cvr_label": float(s.cvr_label),
                    "is_realtime": bool(s.is_realtime),
                    "sample_weight": float(s.sample_weight),
                }
                for s in batch_proto.samples
            ]

            next_ver_num = self.version_num + 1
            next_ver = f"v{next_ver_num}"

            # Run PyTorch incremental backward pass in worker thread so live serving RPCs experience 0ms stall
            next_rec, next_rnk, loss_before, loss_after, drift_l2 = await asyncio.to_thread(
                self.engine_mgr.incremental_finetune,
                next_ver,
                self.current_recall,
                self.current_ranking,
                mixed_records,
                self.calib_records,
            )

            # Dispatch gRPC HotSwap commands to Recall (:50052) and Ranking (:50053) concurrently
            swap_req = pb.HotSwapRequest(
                new_version=next_ver,
                artifact_dir=str(self.engine_mgr.artifacts_root / next_ver),
            )
            async with grpc.aio.insecure_channel(f"{HOST}:{RECALL_PORT}") as rec_ch, \
                       grpc.aio.insecure_channel(f"{HOST}:{RANKING_PORT}") as rnk_ch:
                rec_stub = pb_grpc.RecallServiceStub(rec_ch)
                rnk_stub = pb_grpc.RankingServiceStub(rnk_ch)
                rec_swap, rnk_swap = await asyncio.gather(
                    rec_stub.HotSwapRecallModel(swap_req),
                    rnk_stub.HotSwapRankingModel(swap_req),
                )

            self.current_recall = next_rec
            self.current_ranking = next_rnk
            self.version_num = next_ver_num
            self.next_tick_ts = time.time() + self.interval_sec
            dur_ms = round((time.perf_counter() - t0) * 1000, 1)

            entry = pb.TrainHistoryEntry(
                version=next_ver,
                timestamp=datetime.now().strftime("%H:%M:%S"),
                trigger_source=trigger_source,
                new_positives=batch_proto.new_positive_count,
                new_negatives=batch_proto.new_negative_count,
                replay_samples=batch_proto.replay_count,
                loss_before=round(loss_before, 4),
                loss_after=round(loss_after, 4),
                embedding_drift_l2=round(drift_l2, 4),
                duration_ms=dur_ms,
            )
            self.history.insert(0, entry)
            self.history = self.history[:10]

            if self.on_hotswap_event:
                self.on_hotswap_event({
                    "type": "model_hotswap",
                    "version": next_ver,
                    "trigger_source": trigger_source,
                    "new_positives": entry.new_positives,
                    "new_negatives": entry.new_negatives,
                    "replay_samples": entry.replay_samples,
                    "loss_before": entry.loss_before,
                    "loss_after": entry.loss_after,
                    "embedding_drift_l2": entry.embedding_drift_l2,
                    "duration_ms": dur_ms,
                    "recall_swap_ms": rec_swap.swap_ms,
                    "ranking_swap_ms": rnk_swap.swap_ms,
                    "timestamp": entry.timestamp,
                })

            pending_left = await self._query_pending_samples()
            msg = (
                f"模型已无损热切换至 {next_ver} (吸收新增正例 {entry.new_positives} / 负例 {entry.new_negatives} "
                f"+ 经验回放 {entry.replay_samples}，Loss {entry.loss_before:.4f} -> {entry.loss_after:.4f})"
            )
            return self._build_status(triggered=True, pending=pending_left, msg=msg)

    def _build_status(self, triggered: bool, pending: int, msg: str) -> pb.TrainStatusResponse:
        rem = max(0, int(round(self.next_tick_ts - time.time())))
        return pb.TrainStatusResponse(
            triggered=triggered,
            current_version=f"v{self.version_num}",
            seconds_until_next_tick=rem,
            interval_seconds=self.interval_sec,
            pending_samples=pending,
            message=msg,
            history=self.history,
        )

    async def TriggerIncrementalTrain(self, request: pb.TrainTriggerRequest, context) -> pb.TrainStatusResponse:
        src = request.trigger_source or "manual_cockpit_button"
        return await self._execute_incremental_round(trigger_source=src)

    async def GetTrainerStatus(self, request: pb.EmptyMsg, context) -> pb.TrainStatusResponse:
        pending = await self._query_pending_samples()
        return self._build_status(triggered=False, pending=pending, msg="OnlineTrainer 正常值守中")


async def create_online_trainer_server(
    engine_mgr: TorchRecHubEngineManager,
    calib_records: List[dict],
    init_recall: RecallArtifactBundle,
    init_ranking: RankingArtifactBundle,
    port: int = ONLINE_TRAINER_PORT,
    on_hotswap_event: Optional[Callable[[dict], None]] = None,
) -> tuple[grpc.aio.Server, OnlineTrainerServicer]:
    servicer = OnlineTrainerServicer(
        engine_mgr=engine_mgr,
        calib_records=calib_records,
        init_recall=init_recall,
        init_ranking=init_ranking,
        on_hotswap_event=on_hotswap_event,
    )
    server = grpc.aio.server()
    pb_grpc.add_OnlineTrainerServiceServicer_to_server(servicer, server)
    server.add_insecure_port(f"{HOST}:{port}")
    await server.start()
    servicer.start_background_ticker()
    return server, servicer
