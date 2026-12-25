"""
[Microservice 2 · :50052] RecallService
Executes 3-channel parallel candidate retrieval powered by Torch-RecHub:
  1. DSSM Two-Tower Vector ANN Channel (via Torch-RecHub serving.builder_factory("faiss"))
  2. HSTU Temporal Transduction + RQVAE Semantic-ID Prefix Channel (rescuing zero-history cold-start new items!)
  3. Okapi BM25 + Vector RRF Fusion Channel (automatically engaged when search_query is present)
Supports zero-downtime Double-Buffer HotSwap via `HotSwapRecallModel` RPC.
"""

from __future__ import annotations

from collections import defaultdict
import time
from typing import Dict, List, Set

import grpc
import numpy as np
import torch

from common.config import HOST, RECALL_PORT, SEQ_MAX_LEN
from common.data_foundry import CosmosDataFoundry
from common.feature_registry import (
    RecallArtifactBundle,
    TorchRecHubEngineManager,
    pad_left_sequence,
)
from proto import cosmos_mesh_pb2 as pb
from proto import cosmos_mesh_pb2_grpc as pb_grpc
from torch_rechub.serving import builder_factory


class RecallServicer(pb_grpc.RecallServiceServicer):
    def __init__(
        self,
        foundry: CosmosDataFoundry,
        engine_mgr: TorchRecHubEngineManager,
        initial_bundle: RecallArtifactBundle,
    ):
        self.foundry = foundry
        self.engine_mgr = engine_mgr
        # Atomic double-buffer reference: readers grab local pointer `bundle = self._active_bundle` lock-free!
        self._active_bundle = initial_bundle

    async def RetrieveCandidates(self, request: pb.RecallRequest, context) -> pb.RecallResponse:
        t0 = time.perf_counter()
        bundle = self._active_bundle
        uctx = request.user_ctx
        persona = uctx.persona
        query = (request.search_query or "").strip()
        top_k = request.top_k or 32

        seen_set: Set[int] = set(uctx.seen_item_ids) if not query else set()
        hist_items = list(uctx.hist_item_ids)

        candidate_channels: Dict[int, List[str]] = defaultdict(list)
        candidate_scores: Dict[int, float] = defaultdict(float)
        channel_stats: List[pb.ChannelStat] = []

        # -------- Channel 1: Torch-RecHub DSSM Two-Tower + Faiss ANN --------
        t_c1 = time.perf_counter()
        with torch.no_grad():
            x_user = {
                "user_id": torch.tensor([persona.user_id], dtype=torch.int64),
                "age_bucket": torch.tensor([max(persona.age_bucket, 1)], dtype=torch.int64),
                "city_tier": torch.tensor([max(persona.city_tier, 1)], dtype=torch.int64),
                "hist_item_id": torch.from_numpy(pad_left_sequence(hist_items, SEQ_MAX_LEN)).unsqueeze(0),
            }
            user_vec = bundle.dssm.user_tower(x_user).detach().cpu()  # [1, D]

            # Query via Torch-RecHub's Faiss builder_factory context
            k_vec = min(26, len(bundle.item_ids))
            try:
                fb = builder_factory("faiss", index_type="Flat", metric="IP")
                with fb.from_embeddings(bundle.item_embeddings) as indexer:
                    row_ids, sim_scores = indexer.query(user_vec, top_k=k_vec)
                vec_rows = row_ids[0].numpy()
                vec_sims = sim_scores[0].numpy()
            except Exception:
                sims = (user_vec @ bundle.item_embeddings.T).squeeze(0)
                top_vals, top_idxs = torch.topk(sims, k=k_vec)
                vec_rows = top_idxs.numpy()
                vec_sims = top_vals.numpy()

        c1_count = 0
        for rank_idx, (r_idx, sim_val) in enumerate(zip(vec_rows, vec_sims), start=1):
            if r_idx < 0:
                continue
            iid = int(bundle.item_ids[r_idx])
            if iid in seen_set:
                continue
            candidate_channels[iid].append("DSSM_Vector")
            candidate_scores[iid] += float(sim_val) * 0.6 + 1.0 / (20.0 + rank_idx)
            c1_count += 1
        channel_stats.append(
            pb.ChannelStat(channel_name="DSSM_Faiss_Vector", count=c1_count, latency_ms=round((time.perf_counter() - t_c1) * 1000, 2))
        )

        # -------- Channel 2: Torch-RecHub HSTU Temporal Transduction + RQVAE Semantic-ID Cold-Start --------
        t_c2 = time.perf_counter()
        c2_hstu_count = 0
        c2_rq_count = 0

        if hist_items:
            with torch.no_grad():
                seq_t = torch.from_numpy(pad_left_sequence(hist_items, SEQ_MAX_LEN)).unsqueeze(0)
                td_t = torch.arange(SEQ_MAX_LEN - 1, -1, -1, dtype=torch.int64).unsqueeze(0) * 60
                hstu_logits = bundle.hstu(seq_t, td_t)[0, -1, :]  # [V]
                hstu_logits[0] = -1e9
                _, hstu_top = torch.topk(hstu_logits, k=min(14, len(self.foundry.items)))

            for rank_idx, iid_t in enumerate(hstu_top.tolist(), start=1):
                if iid_t in self.foundry.items and iid_t not in seen_set:
                    candidate_channels[iid_t].append("HSTU_Seq")
                    candidate_scores[iid_t] += 1.15 / (18.0 + rank_idx)
                    c2_hstu_count += 1

            # RQVAE Semantic-ID Prefix Expansion: matches sibling items sharing <a_x><b_y> (including cold-start new items!)
            recent_prefixes: List[str] = []
            for h_iid in reversed(hist_items[-4:]):
                sid = bundle.semantic_ids.get(h_iid, "")
                if sid:
                    prefix = ">".join(sid.split(">")[:2]) + ">"
                    if prefix not in recent_prefixes:
                        recent_prefixes.append(prefix)

            for prefix in recent_prefixes[:3]:
                for sib_iid in bundle.semantic_prefix_buckets.get(prefix, []):
                    if sib_iid in seen_set:
                        continue
                    item_obj = self.foundry.items[sib_iid]
                    tag = "RQVAE_ColdStart" if item_obj.is_new_cold_item else "RQVAE_SemanticID"
                    if tag not in candidate_channels[sib_iid]:
                        candidate_channels[sib_iid].append(tag)
                    boost = 0.085 if item_obj.is_new_cold_item else 0.055
                    candidate_scores[sib_iid] += boost
                    c2_rq_count += 1
        else:
            # Pure cold-start user (0 history): sample diverse Semantic-ID prefix representatives across all 6 categories!
            for prefix, bucket_iids in list(bundle.semantic_prefix_buckets.items())[:12]:
                for sib_iid in bucket_iids[:2]:
                    if sib_iid not in seen_set:
                        candidate_channels[sib_iid].append("RQVAE_ColdExplore")
                        candidate_scores[sib_iid] += 0.06
                        c2_rq_count += 1

        channel_stats.append(
            pb.ChannelStat(
                channel_name="HSTU_&_RQVAE_Generative",
                count=c2_hstu_count + c2_rq_count,
                latency_ms=round((time.perf_counter() - t_c2) * 1000, 2),
            )
        )

        # -------- Channel 3: Search BM25 Lexical + RRF Fusion (when search_query is provided) --------
        bm25_hit_ids: Set[int] = set()
        if query:
            t_c3 = time.perf_counter()
            bm25_hits = self.foundry.bm25.search(query, top_k=20)
            for rank_idx, (iid, bm_score) in enumerate(bm25_hits, start=1):
                bm25_hit_ids.add(iid)
                candidate_channels[iid].append("BM25_Search")
                # Strong RRF + lexical boost so explicit user search intent dominates
                candidate_scores[iid] += 3.5 / (10.0 + rank_idx) + min(bm_score * 0.08, 0.9)
            channel_stats.append(
                pb.ChannelStat(
                    channel_name="BM25_Lexical_RRF",
                    count=len(bm25_hits),
                    latency_ms=round((time.perf_counter() - t_c3) * 1000, 2),
                )
            )

        # Guarantee active promoted ad items enter candidate pool (using BM25 token match when searching)
        q_tokens = set(self.foundry.bm25.tokenize(query)) if query else set()
        for camp in self.foundry.campaigns.values():
            for ad_iid in camp.promoted_item_ids:
                if ad_iid not in seen_set:
                    ad_matches_query = (
                        not query
                        or ad_iid in bm25_hit_ids
                        or bool(q_tokens & set(self.foundry.bm25.doc_tokens.get(ad_iid, [])))
                    )
                    if ad_matches_query:
                        if "Ad_DNF_Targeting" not in candidate_channels[ad_iid]:
                            candidate_channels[ad_iid].append("Ad_DNF_Targeting")
                        candidate_scores[ad_iid] += 0.03

        # Sort & assemble top-K RecalledCandidate protos
        ranked_iids = sorted(candidate_scores.keys(), key=lambda i: candidate_scores[i], reverse=True)[:top_k]
        proto_cands: List[pb.RecalledCandidate] = []
        for iid in ranked_iids:
            it = self.foundry.items[iid]
            proto_cands.append(
                pb.RecalledCandidate(
                    item_id=it.item_id,
                    cate_id=it.cate_id,
                    title=it.title,
                    category_name=it.category_name,
                    price=it.price,
                    is_new_cold_item=it.is_new_cold_item,
                    is_ad=it.is_ad,
                    campaign_id=it.campaign_id,
                    semantic_id=bundle.semantic_ids.get(iid, "<a_0><b_0><c_0>"),
                    channels=candidate_channels[iid],
                    recall_score=round(candidate_scores[iid], 4),
                    tags=it.tags,
                )
            )

        total_ms = round((time.perf_counter() - t0) * 1000, 2)
        return pb.RecallResponse(
            candidates=proto_cands,
            channel_stats=channel_stats,
            model_version=bundle.version,
            total_ms=total_ms,
        )

    async def HotSwapRecallModel(self, request: pb.HotSwapRequest, context) -> pb.HotSwapResponse:
        t0 = time.perf_counter()
        rec_bundle, _ = self.engine_mgr.load_snapshot(request.new_version)
        # Atomic reference swap (zero lock contention for inflight coroutines!)
        self._active_bundle = rec_bundle
        swap_ms = round((time.perf_counter() - t0) * 1000, 2)
        return pb.HotSwapResponse(
            ok=True,
            active_version=rec_bundle.version,
            detail=f"RecallService atomically swapped DSSM + Faiss + HSTU to {rec_bundle.version}",
            swap_ms=swap_ms,
        )


async def create_recall_server(
    foundry: CosmosDataFoundry,
    engine_mgr: TorchRecHubEngineManager,
    initial_bundle: RecallArtifactBundle,
    port: int = RECALL_PORT,
) -> grpc.aio.Server:
    server = grpc.aio.server()
    pb_grpc.add_RecallServiceServicer_to_server(
        RecallServicer(foundry, engine_mgr, initial_bundle), server
    )
    server.add_insecure_port(f"{HOST}:{port}")
    await server.start()
    return server
