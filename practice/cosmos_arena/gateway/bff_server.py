"""
[:8080] Edge BFF (Backend-For-Frontend) & Live SSE Telemetry Gateway.
Serves the zero-build interactive Split-Screen Cockpit UI to the browser,
fans out user requests across the 5 internal gRPC microservices (:50051 ~ :50055),
measures real Protobuf wire byte sizes & RPC hop latencies, tracks rank evolution across model versions,
and streams live telemetry + 60s model hot-swap events over Server-Sent Events (SSE).
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
import time
from typing import Dict, List, Set

from aiohttp import web
import grpc

from common.config import (
    AD_AUCTION_PORT,
    BFF_WEB_PORT,
    FEATURE_STORE_PORT,
    HOST,
    ONLINE_TRAINER_PORT,
    RANKING_PORT,
    RECALL_PORT,
)
from common.data_foundry import CosmosDataFoundry
from proto import cosmos_mesh_pb2 as pb
from proto import cosmos_mesh_pb2_grpc as pb_grpc

STATIC_DIR = Path(__file__).resolve().parent / "static"


class BffGatewayApp:
    def __init__(self, foundry: CosmosDataFoundry):
        self.foundry = foundry
        self.sse_queues: Set[asyncio.Queue] = set()
        # Store previous rank order per (user_id, search_query) to highlight genuine rank jumps without search/feed false diffs
        self.last_user_ranks: Dict[tuple[int, str], tuple[str, Dict[int, int]]] = {}
        # Per-user short-term impression fatigue set so clicking "换一刷" genuinely rotates fresh candidates into top-8!
        self.refresh_cooldown_items: Dict[int, List[int]] = {}

        self.fs_ch = grpc.aio.insecure_channel(f"{HOST}:{FEATURE_STORE_PORT}")
        self.rec_ch = grpc.aio.insecure_channel(f"{HOST}:{RECALL_PORT}")
        self.rnk_ch = grpc.aio.insecure_channel(f"{HOST}:{RANKING_PORT}")
        self.ads_ch = grpc.aio.insecure_channel(f"{HOST}:{AD_AUCTION_PORT}")
        self.trn_ch = grpc.aio.insecure_channel(f"{HOST}:{ONLINE_TRAINER_PORT}")

        self.fs_stub = pb_grpc.FeatureStoreServiceStub(self.fs_ch)
        self.rec_stub = pb_grpc.RecallServiceStub(self.rec_ch)
        self.rnk_stub = pb_grpc.RankingServiceStub(self.rnk_ch)
        self.ads_stub = pb_grpc.AdAuctionServiceStub(self.ads_ch)
        self.trn_stub = pb_grpc.OnlineTrainerServiceStub(self.trn_ch)

    def broadcast_sse(self, payload: dict) -> None:
        dead: List[asyncio.Queue] = []
        for q in self.sse_queues:
            try:
                q.put_nowait(payload)
            except asyncio.QueueFull:
                dead.append(q)
        for q in dead:
            self.sse_queues.discard(q)

    async def close_channels(self) -> None:
        await asyncio.gather(
            self.fs_ch.close(),
            self.rec_ch.close(),
            self.rnk_ch.close(),
            self.ads_ch.close(),
            self.trn_ch.close(),
            return_exceptions=True,
        )

    async def handle_index(self, request: web.Request) -> web.FileResponse:
        return web.FileResponse(STATIC_DIR / "index.html")

    async def handle_bootstrap(self, request: web.Request) -> web.Response:
        stats, trn_status, budgets_resp = await asyncio.gather(
            self.fs_stub.GetStoreStats(pb.EmptyMsg()),
            self.trn_stub.GetTrainerStatus(pb.EmptyMsg()),
            self.ads_stub.GetBudgets(pb.EmptyMsg()),
        )
        personas = [
            {
                "user_id": p.user_id,
                "name": p.name,
                "avatar_emoji": p.avatar_emoji,
                "archetype": p.archetype,
                "bio": p.bio,
            }
            for p in stats.personas
        ]
        return web.json_response({
            "personas": personas,
            "store": {
                "pending_samples": stats.pending_realtime_samples,
                "total_clicks": stats.total_realtime_clicks,
                "total_purchases": stats.total_realtime_purchases,
            },
            "trainer": self._trainer_to_dict(trn_status),
            "budgets": [self._budget_to_dict(b) for b in budgets_resp.budget_statuses],
        })

    async def handle_feed(self, request: web.Request) -> web.Response:
        t_all = time.perf_counter()
        uid = int(request.query.get("user_id", "101"))
        query = request.query.get("q", "").strip()
        is_manual_refresh = request.query.get("refresh", "0") == "1"
        rpc_spans: List[dict] = []

        # Hop 1: FeatureStoreService (:50051)
        t1 = time.perf_counter()
        u_req = pb.UserContextRequest(user_id=uid)
        u_ctx = await self.fs_stub.GetUserContext(u_req)
        h1_ms = round((time.perf_counter() - t1) * 1000, 2)
        rpc_spans.append({
            "hop": "1. FeatureStoreService",
            "endpoint": f"{HOST}:{FEATURE_STORE_PORT}",
            "method": "GetUserContext",
            "req_bytes": u_req.ByteSize(),
            "resp_bytes": u_ctx.ByteSize(),
            "latency_ms": h1_ms,
            "note": f"读取实时历史序列 {len(u_ctx.hist_item_ids)} 条 · 已读去重池 {len(u_ctx.seen_item_ids)} 条",
        })

        # Hop 2: RecallService (:50052)
        t2 = time.perf_counter()
        rec_req = pb.RecallRequest(user_ctx=u_ctx, search_query=query, top_k=32)
        rec_resp = await self.rec_stub.RetrieveCandidates(rec_req)
        h2_ms = round((time.perf_counter() - t2) * 1000, 2)
        ch_desc = " + ".join(f"{cs.channel_name}({cs.count})" for cs in rec_resp.channel_stats)
        rpc_spans.append({
            "hop": "2. RecallService",
            "endpoint": f"{HOST}:{RECALL_PORT}",
            "method": "RetrieveCandidates",
            "req_bytes": rec_req.ByteSize(),
            "resp_bytes": rec_resp.ByteSize(),
            "latency_ms": h2_ms,
            "note": f"[{rec_resp.model_version}] {ch_desc} -> 合并去重 {len(rec_resp.candidates)} 条",
        })

        # Hop 3: RankingService (:50053)
        t3 = time.perf_counter()
        rnk_req = pb.RankingRequest(user_ctx=u_ctx, candidates=rec_resp.candidates)
        rnk_resp = await self.rnk_stub.RankCandidates(rnk_req)
        h3_ms = round((time.perf_counter() - t3) * 1000, 2)
        rpc_spans.append({
            "hop": "3. RankingService",
            "endpoint": f"{HOST}:{RANKING_PORT}",
            "method": "RankCandidates",
            "req_bytes": rnk_req.ByteSize(),
            "resp_bytes": rnk_resp.ByteSize(),
            "latency_ms": h3_ms,
            "note": f"[{rnk_resp.model_version}] Torch-RecHub DIN+ESMM 批量打分 & 保序校准 (PCOC={rnk_resp.pcoc_calibration_ratio:.2f})",
        })

        # Apply impression-fatigue decay when user explicitly clicks "换一刷" so fresh candidates surface naturally
        ranked_for_mix = list(rnk_resp.ranked_items)
        cooldown_ids = set(self.refresh_cooldown_items.get(uid, [])) if (is_manual_refresh and not query) else set()
        if cooldown_ids:
            adjusted: List[pb.RankedCandidate] = []
            for rc in ranked_for_mix:
                clone = pb.RankedCandidate()
                clone.CopyFrom(rc)
                if not clone.item.is_ad and clone.item.item_id in cooldown_ids:
                    clone.final_utility_score = round(clone.final_utility_score * 0.58, 4)
                adjusted.append(clone)
            adjusted.sort(key=lambda r: r.final_utility_score, reverse=True)
            ranked_for_mix = adjusted

        # Hop 4: AdAuctionService (:50054)
        t4 = time.perf_counter()
        mix_req = pb.AuctionMixRequest(user_id=uid, search_query=query, ranked_items=ranked_for_mix, feed_size=8)
        mix_resp = await self.ads_stub.RunAuctionAndMix(mix_req)
        h4_ms = round((time.perf_counter() - t4) * 1000, 2)
        rpc_spans.append({
            "hop": "4. AdAuctionService",
            "endpoint": f"{HOST}:{AD_AUCTION_PORT}",
            "method": "RunAuctionAndMix",
            "req_bytes": mix_req.ByteSize(),
            "resp_bytes": mix_resp.ByteSize(),
            "latency_ms": h4_ms,
            "note": f"MMR 类目打散 + GSP 二价拍卖 · 动态 AdLoad={int(mix_resp.dynamic_ad_load * 100)}%",
        })

        # Compute Rank Diff scoped by (user_id, query) so search/feed switches never create fake rank jumps
        cur_ver = rnk_resp.model_version
        rank_key = (uid, query)
        full_ranking_map = {rc.item.item_id: idx + 1 for idx, rc in enumerate(rnk_resp.ranked_items)}
        prev_ver, prev_ranks = self.last_user_ranks.get(rank_key, (cur_ver, {}))
        version_changed = prev_ver != cur_ver

        cards_json: List[dict] = []
        for fc in mix_resp.feed_cards:
            rc = fc.candidate
            it = rc.item
            iid = it.item_id
            prev_pos = prev_ranks.get(iid)
            rank_delta = (prev_pos - fc.slot_position) if prev_pos is not None else None
            is_newly_surfaced = bool(prev_ranks and prev_pos is None)

            cards_json.append({
                "slot": fc.slot_position,
                "item_id": iid,
                "cate_id": it.cate_id,
                "category_name": it.category_name,
                "title": it.title,
                "price": it.price,
                "tags": it.tags,
                "is_new_cold_item": it.is_new_cold_item,
                "is_ad_slot": fc.is_ad_slot,
                "campaign_id": it.campaign_id,
                "advertiser_name": fc.advertiser_name,
                "ecpm": fc.ecpm,
                "clearing_cpc": fc.clearing_cpc,
                "semantic_id": it.semantic_id,
                "channels": list(it.channels),
                "raw_ctr": rc.raw_ctr_score,
                "pctr": rc.calibrated_pctr,
                "pcvr": rc.calibrated_pcvr,
                "pctcvr": rc.calibrated_pctcvr,
                "utility": rc.final_utility_score,
                "rerank_reason": fc.rerank_reason,
                "din_attention": [
                    {"item_id": a.hist_item_id, "title": a.hist_item_title, "weight": a.attention_weight}
                    for a in rc.din_attention_hits
                ],
                "rank_delta": rank_delta,
                "is_newly_surfaced": is_newly_surfaced,
                "version_changed": version_changed,
            })

        if not is_manual_refresh:
            self.last_user_ranks[rank_key] = (cur_ver, full_ranking_map)

        # Update rolling impression fatigue window (bounded to 14 organic items so cycling wraps smoothly)
        shown_organic = [fc.candidate.item.item_id for fc in mix_resp.feed_cards if not fc.is_ad_slot]
        prev_cool = self.refresh_cooldown_items.get(uid, [])
        merged_cool = (prev_cool + [i for i in shown_organic if i not in prev_cool])[-14:] if is_manual_refresh else shown_organic
        self.refresh_cooldown_items[uid] = merged_cool

        hist_details = [
            {
                "item_id": hid,
                "title": self.foundry.items[hid].title[:15],
                "category": self.foundry.items[hid].category_name,
            }
            for hid in reversed(u_ctx.hist_item_ids)
            if hid in self.foundry.items
        ]

        trn_status = await self.trn_stub.GetTrainerStatus(pb.EmptyMsg())
        e2e_ms = round((time.perf_counter() - t_all) * 1000, 2)

        result_payload = {
            "user_id": uid,
            "persona": {
                "user_id": u_ctx.persona.user_id,
                "name": u_ctx.persona.name,
                "avatar_emoji": u_ctx.persona.avatar_emoji,
                "archetype": u_ctx.persona.archetype,
                "bio": u_ctx.persona.bio,
                "realtime_clicks": u_ctx.realtime_click_count,
                "disliked_cates": [self.foundry.items[next(i for i in self.foundry.items if self.foundry.items[i].cate_id == c)].category_name for c in u_ctx.disliked_cate_ids],
            },
            "history": hist_details,
            "model_version": cur_ver,
            "e2e_ms": e2e_ms,
            "rpc_spans": rpc_spans,
            "channel_stats": [
                {"name": cs.channel_name, "count": cs.count, "latency_ms": cs.latency_ms}
                for cs in rec_resp.channel_stats
            ],
            "cards": cards_json,
            "auction_sheet": [
                {
                    "campaign_id": a.campaign_id,
                    "advertiser_name": a.advertiser_name,
                    "item_title": a.item_title,
                    "target_cpa": a.target_cpa,
                    "pctr": a.pctr,
                    "pcvr": a.pcvr,
                    "pid_lambda": a.pid_lambda,
                    "effective_ecpm": a.effective_ecpm,
                    "clearing_cpc": a.clearing_cpc,
                    "won_slot": a.won_slot,
                }
                for a in mix_resp.auction_sheet
            ],
            "budgets": [self._budget_to_dict(b) for b in mix_resp.budget_statuses],
            "trainer": self._trainer_to_dict(trn_status),
        }
        return web.json_response(result_payload)

    async def handle_interact(self, request: web.Request) -> web.Response:
        body = await request.json()
        uid = int(body.get("user_id", 101))
        iid = int(body.get("item_id", 1))
        ev_type = body.get("event_type", "click")
        is_ad = bool(body.get("is_ad", False))
        camp_id = int(body.get("campaign_id", 0))
        clearing_cpc = float(body.get("clearing_cpc", 0.0))
        impressed = [int(x) for x in body.get("impressed_item_ids", [])]

        ack = await self.fs_stub.RecordInteraction(
            pb.InteractionEvent(
                user_id=uid,
                item_id=iid,
                event_type=ev_type,
                is_ad=is_ad,
                campaign_id=camp_id,
                clearing_cpc=clearing_cpc,
                timestamp=int(time.time()),
                impressed_item_ids=impressed,
            )
        )

        ad_charge_info = None
        if is_ad and camp_id > 0 and ev_type in ("click", "purchase"):
            charge_resp = await self.ads_stub.ChargeAdClick(
                pb.AdChargeRequest(
                    campaign_id=camp_id,
                    clearing_cpc=clearing_cpc,
                    is_conversion=(ev_type == "purchase"),
                )
            )
            if charge_resp.ok:
                ad_charge_info = self._budget_to_dict(charge_resp.updated_campaign)

        self.refresh_cooldown_items.pop(uid, None)
        if ev_type == "reset_persona":
            for k in [k for k in self.last_user_ranks if k[0] == uid]:
                self.last_user_ranks.pop(k, None)
            await self.ads_stub.ChargeAdClick(pb.AdChargeRequest(campaign_id=-1, clearing_cpc=0.0, is_conversion=False))

        trn_status = await self.trn_stub.GetTrainerStatus(pb.EmptyMsg())
        event_msg = {
            "type": "interaction_ack",
            "ok": ack.ok,
            "message": ack.message,
            "pending_samples": ack.pending_samples,
            "ad_charge": ad_charge_info,
            "trainer": self._trainer_to_dict(trn_status),
        }
        self.broadcast_sse(event_msg)
        return web.json_response(event_msg)

    async def handle_trigger_train(self, request: web.Request) -> web.Response:
        resp = await self.trn_stub.TriggerIncrementalTrain(
            pb.TrainTriggerRequest(trigger_source="manual_cockpit_button")
        )
        return web.json_response(self._trainer_to_dict(resp))

    async def handle_status(self, request: web.Request) -> web.Response:
        trn_status = await self.trn_stub.GetTrainerStatus(pb.EmptyMsg())
        return web.json_response(self._trainer_to_dict(trn_status))

    async def handle_sse(self, request: web.Request) -> web.StreamResponse:
        resp = web.StreamResponse(
            status=200,
            reason="OK",
            headers={
                "Content-Type": "text/event-stream",
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            },
        )
        await resp.prepare(request)
        q: asyncio.Queue = asyncio.Queue(maxsize=32)
        self.sse_queues.add(q)
        try:
            await resp.write(b'data: {"type":"connected"}\n\n')
            while True:
                payload = await q.get()
                chunk = f"data: {json.dumps(payload, ensure_ascii=False)}\n\n".encode("utf-8")
                await resp.write(chunk)
        except (asyncio.CancelledError, ConnectionResetError):
            pass
        finally:
            self.sse_queues.discard(q)
        return resp

    @staticmethod
    def _budget_to_dict(b: pb.CampaignBudgetStatus) -> dict:
        return {
            "campaign_id": b.campaign_id,
            "advertiser_name": b.advertiser_name,
            "target_category": b.target_category,
            "daily_budget": b.daily_budget,
            "spent_budget": b.spent_budget,
            "target_cpa": b.target_cpa,
            "pid_lambda": b.pid_lambda,
            "clicks": b.clicks,
            "conversions": b.conversions,
        }

    @staticmethod
    def _trainer_to_dict(t: pb.TrainStatusResponse) -> dict:
        return {
            "triggered": t.triggered,
            "current_version": t.current_version,
            "seconds_until_next_tick": t.seconds_until_next_tick,
            "interval_seconds": t.interval_seconds,
            "pending_samples": t.pending_samples,
            "message": t.message,
            "history": [
                {
                    "version": h.version,
                    "timestamp": h.timestamp,
                    "trigger_source": h.trigger_source,
                    "new_positives": h.new_positives,
                    "new_negatives": h.new_negatives,
                    "replay_samples": h.replay_samples,
                    "loss_before": h.loss_before,
                    "loss_after": h.loss_after,
                    "embedding_drift_l2": h.embedding_drift_l2,
                    "duration_ms": h.duration_ms,
                }
                for h in t.history
            ],
        }


async def start_bff_web_server(
    foundry: CosmosDataFoundry,
    port: int = BFF_WEB_PORT,
) -> tuple[web.AppRunner, BffGatewayApp]:
    bff = BffGatewayApp(foundry)
    app = web.Application()
    app.router.add_get("/", bff.handle_index)
    app.router.add_get("/api/bootstrap", bff.handle_bootstrap)
    app.router.add_get("/api/feed", bff.handle_feed)
    app.router.add_post("/api/interact", bff.handle_interact)
    app.router.add_post("/api/train", bff.handle_trigger_train)
    app.router.add_get("/api/status", bff.handle_status)
    app.router.add_get("/api/events", bff.handle_sse)

    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    site = web.TCPSite(runner, HOST, port)
    await site.start()
    return runner, bff
