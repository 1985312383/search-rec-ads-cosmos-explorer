"""
[Microservice 4 · :50054] AdAuctionService
Implements commercial monetization & ecosystem balance on top of calibrated Torch-RecHub probabilities:
  1. Organic MMR Sliding-Window Category Diversity Reranking
  2. oCPA Effective eCPM Bidding (`eCPM = pid_lambda * TargetCPA * calibrated_pCTCVR * 1000`)
  3. GSP (Generalized Second-Price) Critical Clearing CPC Calculation & Real-Time Budget Deduction
  4. Discrete PID Budget Pacing Controller + Dynamic Ad Load Utility-vs-Revenue Mixing
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
import time
from typing import Dict, List

import grpc

from common.config import AD_AUCTION_PORT, HOST
from common.data_foundry import AdCampaign, CosmosDataFoundry
from proto import cosmos_mesh_pb2 as pb
from proto import cosmos_mesh_pb2_grpc as pb_grpc


@dataclass
class LiveCampaignState:
    campaign: AdCampaign
    spent_budget: float = 0.0
    pid_lambda: float = 1.0
    integral_err: float = 0.0
    clicks: int = 0
    conversions: int = 0
    auctions_entered: int = 0


class AdAuctionServicer(pb_grpc.AdAuctionServiceServicer):
    def __init__(self, foundry: CosmosDataFoundry):
        self.foundry = foundry
        self.states: Dict[int, LiveCampaignState] = {
            cid: LiveCampaignState(campaign=camp)
            for cid, camp in foundry.campaigns.items()
        }
        self._lock = asyncio.Lock()

    def _build_budget_protos(self) -> List[pb.CampaignBudgetStatus]:
        out: List[pb.CampaignBudgetStatus] = []
        for cid in sorted(self.states.keys()):
            st = self.states[cid]
            out.append(
                pb.CampaignBudgetStatus(
                    campaign_id=cid,
                    advertiser_name=st.campaign.advertiser_name,
                    target_category=st.campaign.target_category,
                    daily_budget=round(st.campaign.daily_budget, 2),
                    spent_budget=round(st.spent_budget, 2),
                    target_cpa=round(st.campaign.target_cpa, 2),
                    pid_lambda=round(st.pid_lambda, 3),
                    clicks=st.clicks,
                    conversions=st.conversions,
                )
            )
        return out

    async def RunAuctionAndMix(self, request: pb.AuctionMixRequest, context) -> pb.AuctionMixResponse:
        t0 = time.perf_counter()
        feed_size = request.feed_size or 8
        organic_pool: List[pb.RankedCandidate] = []
        ad_pool_by_camp: Dict[int, pb.RankedCandidate] = {}

        for rc in request.ranked_items:
            if rc.item.is_ad and rc.item.campaign_id in self.states:
                cid = rc.item.campaign_id
                # Each advertiser enters its strongest matching creative into this auction
                if cid not in ad_pool_by_camp or rc.calibrated_pctcvr > ad_pool_by_camp[cid].calibrated_pctcvr:
                    ad_pool_by_camp[cid] = rc
            else:
                organic_pool.append(rc)

        # 1. Organic MMR Sliding-Window Diversity Reranking (prevents 6 identical-category items in a row)
        selected_organic: List[tuple[pb.RankedCandidate, str]] = []
        remaining = list(organic_pool)
        recent_cates: List[int] = []

        while remaining and len(selected_organic) < feed_size:
            best_idx = 0
            best_mmr = -1e9
            best_reason = "精排效用最优直出"
            for idx, cand in enumerate(remaining):
                same_cnt = sum(1 for c in recent_cates[-2:] if c == cand.item.cate_id)
                penalty = 0.80 ** same_cnt
                mmr_score = cand.final_utility_score * penalty
                if mmr_score > best_mmr:
                    best_mmr = mmr_score
                    best_idx = idx
                    if cand.item.is_new_cold_item:
                        best_reason = "RQVAE 语义词元新品破冰"
                    elif same_cnt == 0 and idx > 0:
                        best_reason = "MMR 跨类目多样性提权"
                    else:
                        best_reason = "DIN 序列兴趣高分命中"

            chosen = remaining.pop(best_idx)
            selected_organic.append((chosen, best_reason))
            recent_cates.append(chosen.item.cate_id)

        # 2. GSP Second-Price Ad Auction with PID Budget Pacing multiplier lambda_t
        bid_entries: List[tuple[float, int, pb.RankedCandidate, LiveCampaignState]] = []
        async with self._lock:
            for cid, ad_rc in ad_pool_by_camp.items():
                st = self.states[cid]
                st.auctions_entered += 1
                remaining_budget = st.campaign.daily_budget - st.spent_budget
                if remaining_budget <= 1.0:
                    continue
                # oCPA effective eCPM = pid_lambda * TargetCPA * pCTCVR * 1000
                ecpm = st.pid_lambda * st.campaign.target_cpa * max(ad_rc.calibrated_pctcvr, 1e-4) * 1000.0
                bid_entries.append((ecpm, cid, ad_rc, st))

        bid_entries.sort(key=lambda x: x[0], reverse=True)

        # Dynamic Ad Load decision: insert 0, 1, or 2 ads depending on winning ad eCPM floor
        reserve_ecpm = 12.0
        eligible_winners = [b for b in bid_entries if b[0] >= reserve_ecpm]
        max_ads = 2 if (len(eligible_winners) >= 2 and eligible_winners[1][0] >= 24.0) else (1 if eligible_winners else 0)

        auction_sheet: List[pb.AdBidDetail] = []
        winning_ads: List[tuple[pb.RankedCandidate, float, float, str]] = []

        for rank_i, (ecpm, cid, ad_rc, st) in enumerate(bid_entries):
            next_ecpm = bid_entries[rank_i + 1][0] if (rank_i + 1 < len(bid_entries)) else reserve_ecpm
            denom = max(ad_rc.calibrated_pctr * 1000.0, 5.0)
            max_willing_cpc = st.pid_lambda * st.campaign.target_cpa * max(ad_rc.calibrated_pcvr, 0.02)
            gsp_cpc = min(max_willing_cpc, max(0.35, next_ecpm / denom + 0.05))
            won = rank_i < max_ads and ecpm >= reserve_ecpm

            auction_sheet.append(
                pb.AdBidDetail(
                    campaign_id=cid,
                    item_id=ad_rc.item.item_id,
                    advertiser_name=st.campaign.advertiser_name,
                    item_title=ad_rc.item.title,
                    target_cpa=round(st.campaign.target_cpa, 2),
                    pctr=round(ad_rc.calibrated_pctr, 4),
                    pcvr=round(ad_rc.calibrated_pcvr, 4),
                    pid_lambda=round(st.pid_lambda, 3),
                    effective_ecpm=round(ecpm, 2),
                    clearing_cpc=round(gsp_cpc, 2),
                    won_slot=won,
                )
            )
            if won:
                winning_ads.append((ad_rc, round(ecpm, 2), round(gsp_cpc, 2), st.campaign.advertiser_name))

        # 3. Dynamic Mixing: weave winning ads into optimal feed slots (slot 2 and slot 6, 1-indexed 3 & 7)
        target_ad_slots = {2: 0, 6: 1}
        feed_cards: List[pb.FeedCardProto] = []
        org_cursor = 0

        for pos in range(feed_size):
            ad_idx = target_ad_slots.get(pos, -1)
            if 0 <= ad_idx < len(winning_ads):
                ad_rc, ecpm_val, cpc_val, adv_name = winning_ads[ad_idx]
                feed_cards.append(
                    pb.FeedCardProto(
                        slot_position=pos + 1,
                        candidate=ad_rc,
                        is_ad_slot=True,
                        ecpm=ecpm_val,
                        clearing_cpc=cpc_val,
                        advertiser_name=adv_name,
                        rerank_reason=f"GSP 竞价胜出 (eCPM ¥{ecpm_val:.1f} · 二价点击扣费 ¥{cpc_val:.2f})",
                    )
                )
            elif org_cursor < len(selected_organic):
                org_rc, reason = selected_organic[org_cursor]
                org_cursor += 1
                feed_cards.append(
                    pb.FeedCardProto(
                        slot_position=pos + 1,
                        candidate=org_rc,
                        is_ad_slot=False,
                        ecpm=0.0,
                        clearing_cpc=0.0,
                        advertiser_name="",
                        rerank_reason=reason,
                    )
                )

        ad_count = sum(1 for c in feed_cards if c.is_ad_slot)
        ad_load_ratio = round(ad_count / max(len(feed_cards), 1), 3)

        async with self._lock:
            budgets = self._build_budget_protos()

        total_ms = round((time.perf_counter() - t0) * 1000, 2)
        return pb.AuctionMixResponse(
            feed_cards=feed_cards,
            auction_sheet=auction_sheet,
            budget_statuses=budgets,
            dynamic_ad_load=ad_load_ratio,
            total_ms=total_ms,
        )

    async def ChargeAdClick(self, request: pb.AdChargeRequest, context) -> pb.AdChargeResponse:
        # Special campaign_id == -1 resets all campaign budgets & PID states for clean repeatable experiments
        if request.campaign_id == -1:
            async with self._lock:
                for st in self.states.values():
                    st.spent_budget = 0.0
                    st.pid_lambda = 1.0
                    st.integral_err = 0.0
                    st.clicks = 0
                    st.conversions = 0
            return pb.AdChargeResponse(ok=True)

        cid = request.campaign_id
        if cid not in self.states:
            return pb.AdChargeResponse(ok=False)

        async with self._lock:
            st = self.states[cid]
            charge = max(request.clearing_cpc, 0.35)
            # Purchase conversion simulates a realistic oCPA billing chunk so PID pacing visibly throttles down!
            if request.is_conversion:
                charge = min(st.campaign.target_cpa * 0.72, st.campaign.daily_budget - st.spent_budget)
                st.conversions += 1
            else:
                st.clicks += 1

            st.spent_budget = min(st.campaign.daily_budget, st.spent_budget + max(charge, 0.0))

            # Discrete anti-windup PID Budget Pacing:
            # Expected target pacing window starts at 5% so burst clicks/conversions immediately push err < 0 and throttle lambda < 1.0!
            spend_ratio = st.spent_budget / max(st.campaign.daily_budget, 1.0)
            target_ratio = min(0.04 + 0.012 * st.auctions_entered, 0.38)
            err = target_ratio - spend_ratio  # negative when overspending ahead of schedule!
            st.integral_err = max(-0.65, min(0.45, st.integral_err + err * 0.40))
            new_lambda = 1.0 + 1.15 * err + 0.55 * st.integral_err
            st.pid_lambda = max(0.30, min(1.35, new_lambda))

            updated_proto = pb.CampaignBudgetStatus(
                campaign_id=cid,
                advertiser_name=st.campaign.advertiser_name,
                target_category=st.campaign.target_category,
                daily_budget=round(st.campaign.daily_budget, 2),
                spent_budget=round(st.spent_budget, 2),
                target_cpa=round(st.campaign.target_cpa, 2),
                pid_lambda=round(st.pid_lambda, 3),
                clicks=st.clicks,
                conversions=st.conversions,
            )

        return pb.AdChargeResponse(ok=True, updated_campaign=updated_proto)

    async def GetBudgets(self, request: pb.EmptyMsg, context) -> pb.AuctionMixResponse:
        async with self._lock:
            budgets = self._build_budget_protos()
        return pb.AuctionMixResponse(budget_statuses=budgets)


async def create_ad_auction_server(
    foundry: CosmosDataFoundry,
    port: int = AD_AUCTION_PORT,
) -> grpc.aio.Server:
    server = grpc.aio.server()
    pb_grpc.add_AdAuctionServiceServicer_to_server(AdAuctionServicer(foundry), server)
    server.add_insecure_port(f"{HOST}:{port}")
    await server.start()
    return server
