"""
[Microservice 1 · :50051] FeatureStoreService
Manages real-time user behavior ring buffers, impression deduplication filters,
and collects live positive/negative interaction samples + historical replay buffer for 60s online learning.
"""

from __future__ import annotations

import asyncio
from collections import deque
import time
from typing import Deque, Dict, List, Set

import grpc
import numpy as np

from common.config import FEATURE_STORE_PORT, HOST, SEQ_MAX_LEN
from common.data_foundry import CosmosDataFoundry
from proto import cosmos_mesh_pb2 as pb
from proto import cosmos_mesh_pb2_grpc as pb_grpc


class FeatureStoreServicer(pb_grpc.FeatureStoreServiceServicer):
    def __init__(self, foundry: CosmosDataFoundry, historical_pool: List[dict]):
        self.foundry = foundry
        self.historical_pool = historical_pool
        self.rng = np.random.default_rng(2026)

        self.user_hist_items: Dict[int, Deque[int]] = {}
        self.user_hist_times: Dict[int, Deque[int]] = {}
        self.user_seen_items: Dict[int, Set[int]] = {}
        self.user_disliked_cates: Dict[int, Set[int]] = {}
        self.user_realtime_clicks: Dict[int, int] = {}

        now_ts = int(time.time())
        for uid, persona in self.foundry.personas.items():
            q_items: Deque[int] = deque(maxlen=SEQ_MAX_LEN)
            q_times: Deque[int] = deque(maxlen=SEQ_MAX_LEN)
            for idx, iid in enumerate(persona.seed_history[-SEQ_MAX_LEN:]):
                q_items.append(iid)
                q_times.append(now_ts - (len(persona.seed_history) - idx) * 180)
            self.user_hist_items[uid] = q_items
            self.user_hist_times[uid] = q_times
            self.user_seen_items[uid] = set(persona.seed_history)
            self.user_disliked_cates[uid] = set()
            self.user_realtime_clicks[uid] = 0

        self.realtime_sample_queue: List[dict] = []
        self.total_rt_clicks = 0
        self.total_rt_purchases = 0
        self._lock = asyncio.Lock()

    def _persona_to_proto(self, uid: int) -> pb.PersonaInfo:
        p = self.foundry.personas.get(uid) or self.foundry.personas[101]
        return pb.PersonaInfo(
            user_id=p.user_id,
            name=p.name,
            avatar_emoji=p.avatar_emoji,
            archetype=p.archetype,
            age_bucket=p.age_bucket,
            city_tier=p.city_tier,
            device_os=p.device_os,
            bio=p.bio,
        )

    async def GetUserContext(self, request: pb.UserContextRequest, context) -> pb.UserContextResponse:
        uid = request.user_id if request.user_id in self.foundry.personas else 101
        async with self._lock:
            h_items = list(self.user_hist_items[uid])
            h_cates = [self.foundry.items[i].cate_id for i in h_items if i in self.foundry.items]
            h_times = list(self.user_hist_times[uid])
            seen = list(self.user_seen_items[uid])
            disliked = list(self.user_disliked_cates[uid])
            rt_clicks = self.user_realtime_clicks[uid]

        return pb.UserContextResponse(
            persona=self._persona_to_proto(uid),
            hist_item_ids=h_items,
            hist_cate_ids=h_cates,
            hist_timestamps=h_times,
            seen_item_ids=seen,
            disliked_cate_ids=disliked,
            realtime_click_count=rt_clicks,
        )

    async def RecordInteraction(self, request: pb.InteractionEvent, context) -> pb.AckResponse:
        uid = request.user_id if request.user_id in self.foundry.personas else 101
        iid = request.item_id
        if iid not in self.foundry.items:
            return pb.AckResponse(ok=False, message=f"Unknown item_id={iid}", pending_samples=len(self.realtime_sample_queue))

        persona = self.foundry.personas[uid]
        item = self.foundry.items[iid]
        ts = request.timestamp or int(time.time())

        async with self._lock:
            hist_snapshot = list(self.user_hist_items[uid])
            hist_cates_snapshot = [self.foundry.items[x].cate_id for x in hist_snapshot]

            if request.event_type in ("click", "purchase"):
                is_conv = 1.0 if request.event_type == "purchase" else 0.0
                self.total_rt_clicks += 1
                self.user_realtime_clicks[uid] += 1
                if is_conv > 0.5:
                    self.total_rt_purchases += 1

                # 1. Push high-weight real-time positive sample
                self.realtime_sample_queue.append({
                    "user_id": uid,
                    "age_bucket": persona.age_bucket,
                    "city_tier": persona.city_tier,
                    "device_os": persona.device_os,
                    "target_item_id": iid,
                    "target_cate_id": item.cate_id,
                    "norm_price": item.norm_price,
                    "hist_item_ids": hist_snapshot,
                    "hist_cate_ids": hist_cates_snapshot,
                    "click_label": 1.0,
                    "cvr_label": is_conv,
                    "is_realtime": True,
                    "sample_weight": 6.5 if is_conv > 0.5 else 5.0,
                })

                # Co-topic generalization sample so user_id Embedding aligns cleanly with sibling items in same sub_topic
                siblings = [
                    x.item_id for x in self.foundry.items.values()
                    if x.cate_id == item.cate_id and x.sub_topic == item.sub_topic and x.item_id != iid
                ]
                for sib_id in siblings[:2]:
                    sib = self.foundry.items[sib_id]
                    self.realtime_sample_queue.append({
                        "user_id": uid,
                        "age_bucket": persona.age_bucket,
                        "city_tier": persona.city_tier,
                        "device_os": persona.device_os,
                        "target_item_id": sib_id,
                        "target_cate_id": sib.cate_id,
                        "norm_price": sib.norm_price,
                        "hist_item_ids": (hist_snapshot + [iid])[-SEQ_MAX_LEN:],
                        "hist_cate_ids": (hist_cates_snapshot + [item.cate_id])[-SEQ_MAX_LEN:],
                        "click_label": 1.0,
                        "cvr_label": is_conv * 0.5,
                        "is_realtime": True,
                        "sample_weight": 3.5,
                    })

                # 2. Pair impressed-but-skipped items from other categories as real-time contrast negatives
                impressed_others = [
                    imp_id for imp_id in request.impressed_item_ids
                    if imp_id in self.foundry.items and imp_id != iid and self.foundry.items[imp_id].cate_id != item.cate_id
                ]
                if not impressed_others:
                    impressed_others = [
                        x.item_id for x in self.foundry.items.values() if x.cate_id != item.cate_id
                    ][:3]
                for neg_id in impressed_others[:2]:
                    neg_item = self.foundry.items[neg_id]
                    self.realtime_sample_queue.append({
                        "user_id": uid,
                        "age_bucket": persona.age_bucket,
                        "city_tier": persona.city_tier,
                        "device_os": persona.device_os,
                        "target_item_id": neg_id,
                        "target_cate_id": neg_item.cate_id,
                        "norm_price": neg_item.norm_price,
                        "hist_item_ids": hist_snapshot,
                        "hist_cate_ids": hist_cates_snapshot,
                        "click_label": 0.0,
                        "cvr_label": 0.0,
                        "is_realtime": True,
                        "sample_weight": 2.5,
                    })

                # 3. Update live ring buffer & seen filter immediately (0-second fast loop!)
                self.user_hist_items[uid].append(iid)
                self.user_hist_times[uid].append(ts)
                self.user_seen_items[uid].add(iid)
                # Keep seen set bounded so user never runs out of items
                if len(self.user_seen_items[uid]) > 38:
                    oldest = next(iter(self.user_seen_items[uid]))
                    self.user_seen_items[uid].discard(oldest)
                # Clicking an item in a previously disliked category rehabilitates that category
                self.user_disliked_cates[uid].discard(item.cate_id)

            elif request.event_type == "dislike":
                self.user_seen_items[uid].add(iid)
                self.user_disliked_cates[uid].add(item.cate_id)
                self.realtime_sample_queue.append({
                    "user_id": uid,
                    "age_bucket": persona.age_bucket,
                    "city_tier": persona.city_tier,
                    "device_os": persona.device_os,
                    "target_item_id": iid,
                    "target_cate_id": item.cate_id,
                    "norm_price": item.norm_price,
                    "hist_item_ids": hist_snapshot,
                    "hist_cate_ids": hist_cates_snapshot,
                    "click_label": 0.0,
                    "cvr_label": 0.0,
                    "is_realtime": True,
                    "sample_weight": 5.5,
                })

            elif request.event_type == "reset_persona":
                # Reset persona back to initial state for repeatable demos!
                self.user_hist_items[uid].clear()
                self.user_hist_times[uid].clear()
                for idx, seed_iid in enumerate(persona.seed_history[-SEQ_MAX_LEN:]):
                    self.user_hist_items[uid].append(seed_iid)
                    self.user_hist_times[uid].append(ts - (len(persona.seed_history) - idx) * 180)
                self.user_seen_items[uid] = set(persona.seed_history)
                self.user_disliked_cates[uid].clear()
                self.user_realtime_clicks[uid] = 0

            pending = len(self.realtime_sample_queue)

        return pb.AckResponse(
            ok=True,
            message=f"Recorded {request.event_type} on item #{iid} ({item.title[:16]})",
            pending_samples=pending,
        )

    async def FetchIncrementalBatch(self, request: pb.BatchPullRequest, context) -> pb.IncrementalSampleBatch:
        max_new = request.max_new_samples or 256
        replay_ratio = max(request.replay_ratio, 2)

        async with self._lock:
            pulled = self.realtime_sample_queue[:max_new]
            self.realtime_sample_queue = self.realtime_sample_queue[max_new:]

        new_pos = sum(1 for r in pulled if r["click_label"] > 0.5)
        new_neg = len(pulled) - new_pos

        replay_n = min(max(len(pulled) * replay_ratio, 64), len(self.historical_pool))
        replay_indices = self.rng.choice(len(self.historical_pool), size=replay_n, replace=False)
        replay_samples = [self.historical_pool[int(i)] for i in replay_indices]

        combined = pulled + replay_samples
        proto_samples = [
            pb.TrainingSampleProto(
                user_id=r["user_id"],
                age_bucket=r["age_bucket"],
                city_tier=r["city_tier"],
                device_os=r["device_os"],
                target_item_id=r["target_item_id"],
                target_cate_id=r["target_cate_id"],
                norm_price=r["norm_price"],
                hist_item_ids=r["hist_item_ids"],
                hist_cate_ids=r["hist_cate_ids"],
                click_label=float(r["click_label"]),
                cvr_label=float(r["cvr_label"]),
                is_realtime=bool(r.get("is_realtime", False)),
                sample_weight=float(r.get("sample_weight", 1.0)),
            )
            for r in combined
        ]
        return pb.IncrementalSampleBatch(
            samples=proto_samples,
            new_positive_count=new_pos,
            new_negative_count=new_neg,
            replay_count=len(replay_samples),
        )

    async def GetStoreStats(self, request: pb.EmptyMsg, context) -> pb.StoreStatsResponse:
        async with self._lock:
            pending = len(self.realtime_sample_queue)
            clicks = self.total_rt_clicks
            purchases = self.total_rt_purchases
        personas = [self._persona_to_proto(uid) for uid in sorted(self.foundry.personas.keys())]
        return pb.StoreStatsResponse(
            personas=personas,
            pending_realtime_samples=pending,
            total_realtime_clicks=clicks,
            total_realtime_purchases=purchases,
        )


async def create_feature_store_server(
    foundry: CosmosDataFoundry,
    historical_pool: List[dict],
    port: int = FEATURE_STORE_PORT,
) -> grpc.aio.Server:
    server = grpc.aio.server()
    pb_grpc.add_FeatureStoreServiceServicer_to_server(
        FeatureStoreServicer(foundry, historical_pool), server
    )
    server.add_insecure_port(f"{HOST}:{port}")
    await server.start()
    return server
