"""
CosmosArena Unified Cluster Launcher (`launch_cluster.py`).

Supports two deployment topologies without changing a single line of microservice code:
  1. `--topology async-mesh` (Default, Laptop Memory-Saver < 500MB RAM):
     Runs all 5 decoupled `grpc.aio` TCP servers (:50051 ~ :50055) + :8080 Edge BFF Cockpit
     concurrently inside ONE single Python process & asyncio event loop while still communicating
     100% over real localhost TCP sockets and binary Protobuf messages!
  2. `--topology multi-process` (Production Pod Isolation Mode):
     Spawns dedicated OS worker processes per service on the exact same ports.
"""

from __future__ import annotations

import argparse
import asyncio
import multiprocessing as mp
import signal
import sys
import time

from common.config import (
    AD_AUCTION_PORT,
    ARTIFACTS_ROOT,
    BFF_WEB_PORT,
    FEATURE_STORE_PORT,
    HOST,
    INCREMENTAL_INTERVAL_SEC,
    ONLINE_TRAINER_PORT,
    RANKING_PORT,
    RECALL_PORT,
)
from common.data_foundry import CosmosDataFoundry
from common.feature_registry import TorchRecHubEngineManager
from gateway.bff_server import start_bff_web_server
from services.ad_auction_svc import create_ad_auction_server
from services.feature_store_svc import create_feature_store_server
from services.online_trainer_svc import create_online_trainer_server
from services.ranking_svc import create_ranking_server
from services.recall_svc import create_recall_server


def bootstrap_v1_artifacts():
    t0 = time.perf_counter()
    print("=" * 74)
    print("🌌 [CosmosArena] 正在初始化同域搜广推数仓与 Torch-RecHub v1 初始模型底座...")
    foundry = CosmosDataFoundry(seed=2026)
    train_records, calib_records = foundry.generate_offline_logs(num_synthetic_users=160)
    engine_mgr = TorchRecHubEngineManager(foundry, ARTIFACTS_ROOT)
    rec_v1, rnk_v1 = engine_mgr.build_initial_v1(train_records, calib_records)
    elapsed = time.perf_counter() - t0
    print(
        f"✅ [v1 底座就绪 · 耗时 {elapsed:.2f}s] 商品池={len(foundry.items)} (含冷启新品 6 件 / 推广广告 12 件) | "
        f"RQVAE 语义前缀簇={len(rec_v1.semantic_prefix_buckets)} | "
        f"DIN 保序校准 PCOC: {rnk_v1.pcoc_before_calib:.2f} -> {rnk_v1.pcoc_after_calib:.2f}"
    )
    return foundry, train_records, calib_records, engine_mgr, rec_v1, rnk_v1


async def run_async_mesh_cluster(interval_sec: int = INCREMENTAL_INTERVAL_SEC) -> None:
    foundry, train_records, calib_records, engine_mgr, rec_v1, rnk_v1 = bootstrap_v1_artifacts()

    bff_ref = {"app": None}

    def on_hotswap(ev_dict: dict) -> None:
        if bff_ref["app"] is not None:
            bff_ref["app"].broadcast_sse(ev_dict)

    fs_srv = await create_feature_store_server(foundry, train_records, port=FEATURE_STORE_PORT)
    rec_srv = await create_recall_server(foundry, engine_mgr, rec_v1, port=RECALL_PORT)
    rnk_srv = await create_ranking_server(foundry, engine_mgr, rnk_v1, port=RANKING_PORT)
    ads_srv = await create_ad_auction_server(foundry, port=AD_AUCTION_PORT)
    trn_srv, trn_servicer = await create_online_trainer_server(
        engine_mgr,
        calib_records,
        rec_v1,
        rnk_v1,
        port=ONLINE_TRAINER_PORT,
        on_hotswap_event=on_hotswap,
    )
    trn_servicer.interval_sec = interval_sec
    trn_servicer.next_tick_ts = time.time() + interval_sec

    bff_runner, bff_app = await start_bff_web_server(foundry, port=BFF_WEB_PORT)
    bff_ref["app"] = bff_app

    print("-" * 74)
    print("🚀 [Async-Mesh 单进程多端口省内存模式已就绪 · 100% 真实 TCP gRPC 通信]")
    print(f"   ├─ [gRPC] FeatureStoreService  -> {HOST}:{FEATURE_STORE_PORT}")
    print(f"   ├─ [gRPC] RecallService        -> {HOST}:{RECALL_PORT} (DSSM+Faiss / HSTU / RQVAE)")
    print(f"   ├─ [gRPC] RankingService       -> {HOST}:{RANKING_PORT} (DIN+ESMM+Isotonic)")
    print(f"   ├─ [gRPC] AdAuctionService     -> {HOST}:{AD_AUCTION_PORT} (MMR / GSP / PID Pacing)")
    print(f"   ├─ [gRPC] OnlineTrainerService -> {HOST}:{ONLINE_TRAINER_PORT} (每 {interval_sec}s 增量热更新)")
    print(f"   └─ [Web ] 交互与白盒观测驾驶舱 -> http://{HOST}:{BFF_WEB_PORT}")
    print("=" * 74)
    sys.stdout.flush()

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:
            pass

    try:
        await stop_event.wait()
    except (KeyboardInterrupt, asyncio.CancelledError):
        pass
    finally:
        await trn_servicer.stop_background_ticker()
        await bff_app.close_channels()
        await bff_runner.cleanup()
        await asyncio.gather(
            fs_srv.stop(0),
            rec_srv.stop(0),
            rnk_srv.stop(0),
            ads_srv.stop(0),
            trn_srv.stop(0),
        )


def _worker_entry(role: str, interval_sec: int) -> None:
    async def _serve() -> None:
        foundry = CosmosDataFoundry(seed=2026)
        train_records, calib_records = foundry.generate_offline_logs(num_synthetic_users=160)
        engine_mgr = TorchRecHubEngineManager(foundry, ARTIFACTS_ROOT)
        rec_v1, rnk_v1 = engine_mgr.load_snapshot("v1")

        if role == "feature_store":
            srv = await create_feature_store_server(foundry, train_records)
            await srv.wait_for_termination()
        elif role == "recall":
            srv = await create_recall_server(foundry, engine_mgr, rec_v1)
            await srv.wait_for_termination()
        elif role == "ranking":
            srv = await create_ranking_server(foundry, engine_mgr, rnk_v1)
            await srv.wait_for_termination()
        elif role == "ad_auction":
            srv = await create_ad_auction_server(foundry)
            await srv.wait_for_termination()
        elif role == "trainer":
            srv, svc = await create_online_trainer_server(engine_mgr, calib_records, rec_v1, rnk_v1)
            svc.interval_sec = interval_sec
            await srv.wait_for_termination()

    asyncio.run(_serve())


def run_multi_process_cluster(interval_sec: int = INCREMENTAL_INTERVAL_SEC) -> None:
    foundry, _, _, _, _, _ = bootstrap_v1_artifacts()
    roles = ["feature_store", "recall", "ranking", "ad_auction", "trainer"]
    procs = [mp.Process(target=_worker_entry, args=(r, interval_sec), daemon=True) for r in roles]
    for p in procs:
        p.start()
    time.sleep(1.5)

    async def _run_bff() -> None:
        runner, bff_app = await start_bff_web_server(foundry, port=BFF_WEB_PORT)
        print(f"🚀 [Multi-Process 独立多进程集群已启动] 打开浏览器访问 -> http://{HOST}:{BFF_WEB_PORT}")
        try:
            while True:
                await asyncio.sleep(3600)
        finally:
            await bff_app.close_channels()
            await runner.cleanup()

    try:
        asyncio.run(_run_bff())
    except KeyboardInterrupt:
        for p in procs:
            p.terminate()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Launch CosmosArena Search-Rec-Ads gRPC Microservice Sandbox")
    parser.add_argument(
        "--topology",
        choices=["async-mesh", "multi-process"],
        default="async-mesh",
        help="async-mesh (single process <500MB RAM) or multi-process (isolated OS processes)",
    )
    parser.add_argument("--interval", type=int, default=INCREMENTAL_INTERVAL_SEC, help="Auto incremental training interval in seconds")
    args = parser.parse_args()

    if args.topology == "async-mesh":
        try:
            asyncio.run(run_async_mesh_cluster(interval_sec=args.interval))
        except KeyboardInterrupt:
            print("\n👋 CosmosArena 已安全关闭。")
    else:
        run_multi_process_cluster(interval_sec=args.interval)
