"""
[Microservice 3 · :50053] RankingService
Runs Torch-RecHub's DIN (Target Attention sequence ranking) & ESMM (Full-space pCTR/pCVR/pCTCVR),
applies post-hoc IsotonicRegression probability calibration, extracts white-box DIN attention hits,
and supports zero-downtime Double-Buffer HotSwap via `HotSwapRankingModel` RPC.
"""

from __future__ import annotations

import time
from typing import List

import grpc
import numpy as np
import torch

from common.config import HOST, RANKING_PORT, SEQ_MAX_LEN
from common.data_foundry import CosmosDataFoundry
from common.feature_registry import (
    RankingArtifactBundle,
    TorchRecHubEngineManager,
    extract_din_item_attention,
    pad_left_sequence,
)
from proto import cosmos_mesh_pb2 as pb
from proto import cosmos_mesh_pb2_grpc as pb_grpc


class RankingServicer(pb_grpc.RankingServiceServicer):
    def __init__(
        self,
        foundry: CosmosDataFoundry,
        engine_mgr: TorchRecHubEngineManager,
        initial_bundle: RankingArtifactBundle,
    ):
        self.foundry = foundry
        self.engine_mgr = engine_mgr
        self._active_bundle = initial_bundle

    async def RankCandidates(self, request: pb.RankingRequest, context) -> pb.RankingResponse:
        t0 = time.perf_counter()
        bundle = self._active_bundle
        cands = list(request.candidates)
        if not cands:
            return pb.RankingResponse(ranked_items=[], model_version=bundle.version, pcoc_calibration_ratio=bundle.pcoc_after_calib, total_ms=0.1)

        uctx = request.user_ctx
        persona = uctx.persona
        hist_items = list(uctx.hist_item_ids)
        hist_cates = list(uctx.hist_cate_ids)
        disliked_cates = set(uctx.disliked_cate_ids)

        b_size = len(cands)
        h_item_padded = pad_left_sequence(hist_items, SEQ_MAX_LEN)
        h_cate_padded = pad_left_sequence(hist_cates, SEQ_MAX_LEN)

        t_item_arr = np.array([c.item_id for c in cands], dtype=np.int64)
        t_cate_arr = np.array([c.cate_id for c in cands], dtype=np.int64)
        n_price_arr = np.array([self.foundry.items[c.item_id].norm_price for c in cands], dtype=np.float32)

        x_batch = {
            "user_id": torch.full((b_size,), persona.user_id, dtype=torch.int64),
            "age_bucket": torch.full((b_size,), max(persona.age_bucket, 1), dtype=torch.int64),
            "city_tier": torch.full((b_size,), max(persona.city_tier, 1), dtype=torch.int64),
            "device_os": torch.full((b_size,), max(persona.device_os, 1), dtype=torch.int64),
            "target_item_id": torch.from_numpy(t_item_arr),
            "target_cate_id": torch.from_numpy(t_cate_arr),
            "norm_price": torch.from_numpy(n_price_arr),
            "hist_item_id": torch.from_numpy(np.tile(h_item_padded, (b_size, 1))),
            "hist_cate_id": torch.from_numpy(np.tile(h_cate_padded, (b_size, 1))),
        }

        with torch.no_grad():
            bundle.din.eval()
            bundle.esmm.eval()
            raw_din_scores = bundle.din(x_batch).cpu().numpy()       # [B]
            esmm_out = bundle.esmm(x_batch).cpu().numpy()            # [B, 3] -> [cvr, ctr, ctcvr]
            att_matrix = extract_din_item_attention(bundle.din, x_batch)  # [B, SEQ_MAX_LEN]

        # Apply post-hoc Isotonic probability calibration so downstream ad eCPM uses unbiased physical probabilities
        cal_pctr = bundle.calibrator.transform(raw_din_scores)
        raw_pcvr = np.clip(esmm_out[:, 0], 0.01, 0.85)

        ranked_protos: List[pb.RankedCandidate] = []
        for idx, cand in enumerate(cands):
            pctr = float(cal_pctr[idx])
            pcvr = float(raw_pcvr[idx])

            # Negative feedback immediate category suppression
            dislike_factor = 0.22 if cand.cate_id in disliked_cates else 1.0
            pctr *= dislike_factor
            pctcvr = pctr * pcvr

            # Combine personalized ranking score + real-time sequence context + search/semantic recall signal
            has_bm25 = "BM25_Search" in cand.channels
            cold_bonus = 0.035 if cand.is_new_cold_item else 0.0
            recent_cate_matches = sum(1 for hc in hist_cates[-6:] if hc == cand.cate_id)
            seq_affinity_bonus = min(recent_cate_matches * 0.045, 0.16) * dislike_factor
            utility = (
                pctr * 0.72
                + pctcvr * 0.65
                + seq_affinity_bonus
                + (cand.recall_score * 0.42 if has_bm25 else cand.recall_score * 0.08)
                + cold_bonus
            )

            # Extract top-2 semantically coherent DIN Target Attention hits (only attribute when category/topic aligns!)
            att_hits: List[pb.AttentionHit] = []
            if hist_items:
                row_w = att_matrix[idx]
                valid_pairs = [
                    (int(h_item_padded[pos]), float(row_w[pos]))
                    for pos in range(SEQ_MAX_LEN)
                    if h_item_padded[pos] > 0
                    and row_w[pos] > 0.08
                    and self.foundry.items.get(int(h_item_padded[pos])) is not None
                    and self.foundry.items[int(h_item_padded[pos])].cate_id == cand.cate_id
                ]
                valid_pairs.sort(key=lambda x: x[1], reverse=True)
                for h_id, w_val in valid_pairs[:2]:
                    h_title = self.foundry.items[h_id].title[:14]
                    att_hits.append(pb.AttentionHit(hist_item_id=h_id, hist_item_title=h_title, attention_weight=round(w_val, 3)))

            ranked_protos.append(
                pb.RankedCandidate(
                    item=cand,
                    raw_ctr_score=round(float(raw_din_scores[idx]), 4),
                    calibrated_pctr=round(pctr, 4),
                    calibrated_pcvr=round(pcvr, 4),
                    calibrated_pctcvr=round(pctcvr, 5),
                    final_utility_score=round(utility, 4),
                    din_attention_hits=att_hits,
                )
            )

        ranked_protos.sort(key=lambda r: r.final_utility_score, reverse=True)
        total_ms = round((time.perf_counter() - t0) * 1000, 2)
        return pb.RankingResponse(
            ranked_items=ranked_protos,
            model_version=bundle.version,
            pcoc_calibration_ratio=bundle.pcoc_after_calib,
            total_ms=total_ms,
        )

    async def HotSwapRankingModel(self, request: pb.HotSwapRequest, context) -> pb.HotSwapResponse:
        t0 = time.perf_counter()
        _, rnk_bundle = self.engine_mgr.load_snapshot(request.new_version)
        self._active_bundle = rnk_bundle
        swap_ms = round((time.perf_counter() - t0) * 1000, 2)
        return pb.HotSwapResponse(
            ok=True,
            active_version=rnk_bundle.version,
            detail=f"RankingService atomically swapped DIN + ESMM + IsotonicCalibrator to {rnk_bundle.version}",
            swap_ms=swap_ms,
        )


async def create_ranking_server(
    foundry: CosmosDataFoundry,
    engine_mgr: TorchRecHubEngineManager,
    initial_bundle: RankingArtifactBundle,
    port: int = RANKING_PORT,
) -> grpc.aio.Server:
    server = grpc.aio.server()
    pb_grpc.add_RankingServiceServicer_to_server(
        RankingServicer(foundry, engine_mgr, initial_bundle), server
    )
    server.add_insecure_port(f"{HOST}:{port}")
    await server.start()
    return server
