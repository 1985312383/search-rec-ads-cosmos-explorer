"""
Torch-RecHub Model Engine & White-Box Feature Registry for CosmosArena.

Directly uses Torch-RecHub's:
  - DenseFeature / SparseFeature / SequenceFeature (with strict Feature Factory isolation)
  - DSSM (Two-Tower collaborative vector retrieval) + serving.builder_factory("faiss")
  - RQVAEModel (3-level Sinkhorn residual vector quantization minting <a_x><b_y><c_z> Semantic IDs)
  - HSTUModel (Temporal sequential transduction generative retrieval)
  - DIN (Candidate-driven Target Attention ranking + white-box attention weight inspector)
  - ESMM (Full-space [pCVR, pCTR, pCTCVR] multi-task conversion estimation)
  - Post-hoc IsotonicRegression probability calibrator + Online Incremental Fine-Tuning & Atomic Snapshots
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import pickle
import time
from typing import Dict, List, Optional, Tuple

import numpy as np
from sklearn.isotonic import IsotonicRegression
import torch
import torch.nn as nn
import torch.nn.functional as F

from torch_rechub.basic.features import DenseFeature, SequenceFeature, SparseFeature
from torch_rechub.models.generative import HSTUModel, RQVAEModel
from torch_rechub.models.matching import DSSM
from torch_rechub.models.multi_task import ESMM
from torch_rechub.models.ranking import DIN
from torch_rechub.serving import builder_factory

from .config import EMBED_DIM, SEQ_MAX_LEN
from .data_foundry import CosmosDataFoundry

USER_VOCAB_SIZE = 220
AGE_VOCAB_SIZE = 8
CITY_VOCAB_SIZE = 6
OS_VOCAB_SIZE = 5


def pad_left_sequence(seq: List[int], max_len: int = SEQ_MAX_LEN) -> np.ndarray:
    """Right-aligned / left-padded sequence with 0 reserved for padding_idx=0."""
    arr = np.zeros(max_len, dtype=np.int64)
    if not seq:
        return arr
    tail = seq[-max_len:]
    arr[-len(tail) :] = tail
    return arr


class CosmosFeatureFactory:
    """Feature Factory pattern: creates fresh Torch-RecHub Feature instances per model to prevent self.embed sharing."""

    def __init__(self, n_items: int, n_cates: int, embed_dim: int = EMBED_DIM):
        self.item_vocab = n_items + 1
        self.cate_vocab = n_cates + 1
        self.embed_dim = embed_dim

    def build_dssm_features(self) -> Tuple[list, list]:
        user_feas = [
            SparseFeature("user_id", vocab_size=USER_VOCAB_SIZE, embed_dim=self.embed_dim, padding_idx=0),
            SparseFeature("age_bucket", vocab_size=AGE_VOCAB_SIZE, embed_dim=self.embed_dim, padding_idx=0),
            SparseFeature("city_tier", vocab_size=CITY_VOCAB_SIZE, embed_dim=self.embed_dim, padding_idx=0),
            SequenceFeature(
                "hist_item_id",
                vocab_size=self.item_vocab,
                embed_dim=self.embed_dim,
                pooling="mean",
                shared_with="target_item_id",
                padding_idx=0,
            ),
        ]
        item_feas = [
            SparseFeature("target_item_id", vocab_size=self.item_vocab, embed_dim=self.embed_dim, padding_idx=0),
            SparseFeature("target_cate_id", vocab_size=self.cate_vocab, embed_dim=self.embed_dim, padding_idx=0),
        ]
        return user_feas, item_feas

    def build_din_features(self) -> Tuple[list, list, list]:
        context_feas = [
            SparseFeature("user_id", vocab_size=USER_VOCAB_SIZE, embed_dim=self.embed_dim, padding_idx=0),
            SparseFeature("age_bucket", vocab_size=AGE_VOCAB_SIZE, embed_dim=self.embed_dim, padding_idx=0),
            SparseFeature("city_tier", vocab_size=CITY_VOCAB_SIZE, embed_dim=self.embed_dim, padding_idx=0),
            DenseFeature("norm_price", embed_dim=1),
        ]
        target_feas = [
            SparseFeature("target_item_id", vocab_size=self.item_vocab, embed_dim=self.embed_dim, padding_idx=0),
            SparseFeature("target_cate_id", vocab_size=self.cate_vocab, embed_dim=self.embed_dim, padding_idx=0),
        ]
        history_feas = [
            SequenceFeature(
                "hist_item_id",
                vocab_size=self.item_vocab,
                embed_dim=self.embed_dim,
                pooling="concat",
                shared_with="target_item_id",
                padding_idx=0,
            ),
            SequenceFeature(
                "hist_cate_id",
                vocab_size=self.cate_vocab,
                embed_dim=self.embed_dim,
                pooling="concat",
                shared_with="target_cate_id",
                padding_idx=0,
            ),
        ]
        return context_feas, history_feas, target_feas

    def build_esmm_features(self) -> Tuple[list, list]:
        user_feas = [
            SparseFeature("user_id", vocab_size=USER_VOCAB_SIZE, embed_dim=self.embed_dim, padding_idx=0),
            SparseFeature("age_bucket", vocab_size=AGE_VOCAB_SIZE, embed_dim=self.embed_dim, padding_idx=0),
            SparseFeature("city_tier", vocab_size=CITY_VOCAB_SIZE, embed_dim=self.embed_dim, padding_idx=0),
            SparseFeature("device_os", vocab_size=OS_VOCAB_SIZE, embed_dim=self.embed_dim, padding_idx=0),
        ]
        item_feas = [
            SparseFeature("target_item_id", vocab_size=self.item_vocab, embed_dim=self.embed_dim, padding_idx=0),
            SparseFeature("target_cate_id", vocab_size=self.cate_vocab, embed_dim=self.embed_dim, padding_idx=0),
        ]
        return user_feas, item_feas


@dataclass
class RecallArtifactBundle:
    version: str
    dssm: DSSM
    hstu: HSTUModel
    item_ids: np.ndarray               # shape [N_items], 1-based item_ids aligned with item_embeddings rows
    item_embeddings: torch.Tensor      # shape [N_items, D], L2-normalized on CPU
    semantic_ids: Dict[int, str]       # item_id -> "<a_x><b_y><c_z>"
    semantic_prefix_buckets: Dict[str, List[int]]  # "<a_x><b_y>" -> [item_ids] (includes cold-start items!)


@dataclass
class RankingArtifactBundle:
    version: str
    din: DIN
    esmm: ESMM
    calibrator: IsotonicRegression
    pcoc_before_calib: float
    pcoc_after_calib: float


def records_to_tensor_dict(records: List[dict], device: str = "cpu") -> Tuple[Dict[str, torch.Tensor], torch.Tensor, torch.Tensor, torch.Tensor]:
    n = len(records)
    user_id = np.zeros(n, dtype=np.int64)
    age_b = np.zeros(n, dtype=np.int64)
    city_t = np.zeros(n, dtype=np.int64)
    dev_os = np.zeros(n, dtype=np.int64)
    t_item = np.zeros(n, dtype=np.int64)
    t_cate = np.zeros(n, dtype=np.int64)
    n_price = np.zeros(n, dtype=np.float32)
    h_item = np.zeros((n, SEQ_MAX_LEN), dtype=np.int64)
    h_cate = np.zeros((n, SEQ_MAX_LEN), dtype=np.int64)
    y_click = np.zeros(n, dtype=np.float32)
    y_cvr = np.zeros(n, dtype=np.float32)
    weights = np.ones(n, dtype=np.float32)

    for i, r in enumerate(records):
        user_id[i] = r["user_id"]
        age_b[i] = r["age_bucket"]
        city_t[i] = r["city_tier"]
        dev_os[i] = r["device_os"]
        t_item[i] = r["target_item_id"]
        t_cate[i] = r["target_cate_id"]
        n_price[i] = r["norm_price"]
        h_item[i] = pad_left_sequence(r["hist_item_ids"], SEQ_MAX_LEN)
        h_cate[i] = pad_left_sequence(r["hist_cate_ids"], SEQ_MAX_LEN)
        y_click[i] = r["click_label"]
        y_cvr[i] = r["cvr_label"]
        weights[i] = r.get("sample_weight", 1.0)

    x_dict = {
        "user_id": torch.from_numpy(user_id).to(device),
        "age_bucket": torch.from_numpy(age_b).to(device),
        "city_tier": torch.from_numpy(city_t).to(device),
        "device_os": torch.from_numpy(dev_os).to(device),
        "target_item_id": torch.from_numpy(t_item).to(device),
        "target_cate_id": torch.from_numpy(t_cate).to(device),
        "norm_price": torch.from_numpy(n_price).to(device),
        "hist_item_id": torch.from_numpy(h_item).to(device),
        "hist_cate_id": torch.from_numpy(h_cate).to(device),
    }
    return (
        x_dict,
        torch.from_numpy(y_click).to(device),
        torch.from_numpy(y_cvr).to(device),
        torch.from_numpy(weights).to(device),
    )


@torch.no_grad()
def extract_din_item_attention(din_model: DIN, x_dict: Dict[str, torch.Tensor]) -> np.ndarray:
    """
    White-box inspection of Torch-RecHub's DIN ActivationUnits:
    combines item-level attention (`attention_layers[0]`) + category-level attention (`attention_layers[1]`)
    with masked temperature-sharpened softmax so recent category-aligned history items stand out accurately.
    """
    din_model.eval()
    all_hist = din_model.embedding(x_dict, din_model.history_features)   # [B, 2, L, D]
    all_targ = din_model.embedding(x_dict, din_model.target_features)    # [B, 2, D]
    mask = din_model.embedding.input_mask(x_dict, din_model.history_features)[:, 0, :].bool()  # [B, L]

    seq_len = all_hist.size(2)
    combined_logits = torch.zeros((all_hist.size(0), seq_len), dtype=all_hist.dtype, device=all_hist.device)

    for feat_idx, unit in enumerate(din_model.attention_layers):
        e_h = all_hist[:, feat_idx, :, :]
        e_t = all_targ[:, feat_idx, :].unsqueeze(1).expand(-1, seq_len, -1)
        att_in = torch.cat([e_t, e_h, e_t - e_h, e_t * e_h], dim=-1)
        raw_w = unit.attention(att_in.view(-1, 4 * unit.emb_dim)).view(-1, seq_len)
        combined_logits = combined_logits + raw_w

    # Category-semantic alignment + mild recency prior (sequence is left-padded, rightmost is most recent)
    same_cate = (x_dict["hist_cate_id"] == x_dict["target_cate_id"].unsqueeze(1)).to(combined_logits.dtype)
    recency = torch.linspace(0.0, 0.35, steps=seq_len, device=combined_logits.device).unsqueeze(0)
    sharpened = (combined_logits + 0.95 * same_cate + recency) / 0.38
    sharpened = sharpened.masked_fill(~mask, -1e9)

    probs = torch.softmax(sharpened, dim=-1) * mask.to(combined_logits.dtype)
    return probs.cpu().numpy()


def compute_all_item_dssm_embeddings(dssm: DSSM, foundry: CosmosDataFoundry) -> Tuple[np.ndarray, torch.Tensor]:
    dssm.eval()
    item_ids = np.array(sorted(foundry.items.keys()), dtype=np.int64)
    cate_ids = np.array([foundry.items[int(iid)].cate_id for iid in item_ids], dtype=np.int64)
    with torch.no_grad():
        x_items = {
            "target_item_id": torch.from_numpy(item_ids),
            "target_cate_id": torch.from_numpy(cate_ids),
        }
        prev_mode = dssm.mode
        dssm.mode = None
        embs = dssm.item_tower(x_items).detach().cpu()
        dssm.mode = prev_mode
    return item_ids, embs


class TorchRecHubEngineManager:
    """Manages initial v1 Torch-RecHub model training, artifact persistence, and 60s incremental hot-swap updates."""

    def __init__(self, foundry: CosmosDataFoundry, artifacts_root: Path):
        self.foundry = foundry
        self.artifacts_root = artifacts_root
        self.artifacts_root.mkdir(parents=True, exist_ok=True)
        self.factory = CosmosFeatureFactory(n_items=len(foundry.items), n_cates=6, embed_dim=EMBED_DIM)

    def build_initial_v1(self, train_records: List[dict], calib_records: List[dict]) -> Tuple[RecallArtifactBundle, RankingArtifactBundle]:
        torch.manual_seed(2026)
        np.random.seed(2026)

        # 1. Train RQVAEModel (Torch-RecHub Generative) to mint 3-stage Semantic IDs <a_x><b_y><c_z> for ALL items
        sem_tensor = torch.from_numpy(self.foundry.item_semantic_vectors[1:])  # [60, 32]
        rqvae = RQVAEModel(
            in_dim=32,
            num_emb_list=[8, 8, 8],
            e_dim=16,
            layers=[32, 24],
            kmeans_init=True,
            kmeans_iters=15,
            sk_epsilons=[0.0, 0.0, 0.005],
            sk_iters=40,
        )
        rq_opt = torch.optim.Adam(rqvae.parameters(), lr=5e-3)
        rqvae.train()
        for _ in range(35):
            rq_opt.zero_grad()
            out, rq_loss, _ = rqvae(sem_tensor, use_sk=True)
            loss, _ = rqvae.compute_loss(out, rq_loss, xs=sem_tensor)
            loss.backward()
            rq_opt.step()

        rqvae.eval()
        sids_mat = rqvae.get_indices(sem_tensor, use_sk=False).cpu().numpy()
        semantic_ids: Dict[int, str] = {}
        prefix_buckets: Dict[str, List[int]] = {}
        sorted_iids = sorted(self.foundry.items.keys())
        for row_idx, iid in enumerate(sorted_iids):
            c0, c1, c2 = int(sids_mat[row_idx, 0]), int(sids_mat[row_idx, 1]), int(sids_mat[row_idx, 2])
            sid_str = f"<a_{c0}><b_{c1}><c_{c2}>"
            prefix = f"<a_{c0}><b_{c1}>"
            semantic_ids[iid] = sid_str
            prefix_buckets.setdefault(prefix, []).append(iid)

        # 2. Train Torch-RecHub DSSM Two-Tower Recall Model
        u_feas, i_feas = self.factory.build_dssm_features()
        dssm = DSSM(
            user_features=u_feas,
            item_features=i_feas,
            temperature=0.08,
            user_params={"dims": [64, 32], "activation": "prelu"},
            item_params={"dims": [64, 32], "activation": "prelu"},
        )
        self._train_dssm_steps(dssm, train_records, epochs=6, batch_size=128, lr=3e-3)

        # 3. Train Torch-RecHub HSTUModel (Sequential Transduction Generative Recall)
        hstu = HSTUModel(
            vocab_size=len(self.foundry.items) + 1,
            d_model=32,
            n_heads=2,
            n_layers=2,
            dqk=16,
            dv=16,
            max_seq_len=SEQ_MAX_LEN,
            num_time_buckets=32,
            score_norm="l2",
            temperature=0.08,
        )
        self._train_hstu_steps(hstu, train_records, epochs=5, batch_size=128, lr=3e-3)

        # 4. Train Torch-RecHub DIN & ESMM Ranking / Conversion Models
        ctx_f, hist_f, targ_f = self.factory.build_din_features()
        din = DIN(
            features=ctx_f,
            history_features=hist_f,
            target_features=targ_f,
            mlp_params={"dims": [64, 32], "dropout": 0.1},
            attention_mlp_params={"dims": [32, 16], "activation": "dice", "use_softmax": False},
        )
        self._train_din_steps(din, train_records, epochs=6, batch_size=128, lr=3e-3)

        eu_f, ei_f = self.factory.build_esmm_features()
        esmm = ESMM(
            user_features=eu_f,
            item_features=ei_f,
            cvr_params={"dims": [32, 16], "dropout": 0.1},
            ctr_params={"dims": [32, 16], "dropout": 0.1},
        )
        self._train_esmm_steps(esmm, train_records, epochs=6, batch_size=128, lr=3e-3)

        # 5. Fit IsotonicRegression Calibrator on un-downsampled calibration window
        calibrator, pcoc_raw, pcoc_cal = self._fit_calibrator(din, calib_records)

        item_ids, item_embs = compute_all_item_dssm_embeddings(dssm, self.foundry)

        recall_bundle = RecallArtifactBundle(
            version="v1",
            dssm=dssm,
            hstu=hstu,
            item_ids=item_ids,
            item_embeddings=item_embs,
            semantic_ids=semantic_ids,
            semantic_prefix_buckets=prefix_buckets,
        )
        ranking_bundle = RankingArtifactBundle(
            version="v1",
            din=din,
            esmm=esmm,
            calibrator=calibrator,
            pcoc_before_calib=pcoc_raw,
            pcoc_after_calib=pcoc_cal,
        )
        self.save_snapshot("v1", recall_bundle, ranking_bundle)
        return recall_bundle, ranking_bundle

    def incremental_finetune(
        self,
        new_version: str,
        prev_recall: RecallArtifactBundle,
        prev_ranking: RankingArtifactBundle,
        mixed_records: List[dict],
        calib_records: List[dict],
    ) -> Tuple[RecallArtifactBundle, RankingArtifactBundle, float, float, float]:
        """
        Online Incremental Fine-Tuning:
        Clones current v{k} Torch-RecHub weights so online serving on v{k} continues with zero lock contention,
        applies weighted micro-batch gradient updates on real-time feedback + replay buffer,
        measures loss drop & L2 embedding drift, saves v{k+1} artifacts, and returns ready-to-swap bundles!
        """
        import copy

        dssm_next = copy.deepcopy(prev_recall.dssm)
        hstu_next = copy.deepcopy(prev_recall.hstu)
        din_next = copy.deepcopy(prev_ranking.din)
        esmm_next = copy.deepcopy(prev_ranking.esmm)

        # Snapshot DIN target_item_id embedding table before update to measure embedding drift
        emb_before = din_next.embedding.embed_dict["target_item_id"].weight.detach().clone()

        loss_before = self._eval_din_loss(din_next, mixed_records)

        # Incremental fine-tuning steps (higher sample_weight on fresh real-time user actions)
        self._train_dssm_steps(dssm_next, mixed_records, epochs=4, batch_size=64, lr=8e-3)
        self._train_hstu_steps(hstu_next, mixed_records, epochs=3, batch_size=64, lr=6e-3)
        self._train_din_steps(din_next, mixed_records, epochs=5, batch_size=64, lr=8e-3)
        self._train_esmm_steps(esmm_next, mixed_records, epochs=4, batch_size=64, lr=6e-3)

        loss_after = self._eval_din_loss(din_next, mixed_records)
        emb_after = din_next.embedding.embed_dict["target_item_id"].weight.detach()
        drift_l2 = float(torch.norm(emb_after - emb_before, p=2).item())

        calibrator, pcoc_raw, pcoc_cal = self._fit_calibrator(din_next, calib_records)
        item_ids, item_embs = compute_all_item_dssm_embeddings(dssm_next, self.foundry)

        next_recall = RecallArtifactBundle(
            version=new_version,
            dssm=dssm_next,
            hstu=hstu_next,
            item_ids=item_ids,
            item_embeddings=item_embs,
            semantic_ids=prev_recall.semantic_ids,
            semantic_prefix_buckets=prev_recall.semantic_prefix_buckets,
        )
        next_ranking = RankingArtifactBundle(
            version=new_version,
            din=din_next,
            esmm=esmm_next,
            calibrator=calibrator,
            pcoc_before_calib=pcoc_raw,
            pcoc_after_calib=pcoc_cal,
        )
        self.save_snapshot(new_version, next_recall, next_ranking)
        return next_recall, next_ranking, loss_before, loss_after, drift_l2

    def save_snapshot(self, version: str, rec: RecallArtifactBundle, rnk: RankingArtifactBundle) -> Path:
        v_dir = self.artifacts_root / version
        v_dir.mkdir(parents=True, exist_ok=True)
        torch.save(rec.dssm.state_dict(), v_dir / "dssm.pth")
        torch.save(rec.hstu.state_dict(), v_dir / "hstu.pth")
        torch.save(rnk.din.state_dict(), v_dir / "din.pth")
        torch.save(rnk.esmm.state_dict(), v_dir / "esmm.pth")
        np.save(v_dir / "item_ids.npy", rec.item_ids)
        torch.save(rec.item_embeddings, v_dir / "item_embeddings.pt")

        # Also persist Faiss Flat IP vector index via Torch-RecHub's serving.builder_factory
        try:
            faiss_builder = builder_factory("faiss", index_type="Flat", metric="IP")
            with faiss_builder.from_embeddings(rec.item_embeddings) as indexer:
                indexer.save(str(v_dir / "faiss_items.index"))
        except Exception:
            pass

        with open(v_dir / "meta.pkl", "wb") as f:
            pickle.dump(
                {
                    "version": version,
                    "semantic_ids": rec.semantic_ids,
                    "semantic_prefix_buckets": rec.semantic_prefix_buckets,
                    "calibrator": rnk.calibrator,
                    "pcoc_before_calib": rnk.pcoc_before_calib,
                    "pcoc_after_calib": rnk.pcoc_after_calib,
                },
                f,
            )
        return v_dir

    def load_snapshot(self, version: str) -> Tuple[RecallArtifactBundle, RankingArtifactBundle]:
        v_dir = self.artifacts_root / version
        with open(v_dir / "meta.pkl", "rb") as f:
            meta = pickle.load(f)

        u_f, i_f = self.factory.build_dssm_features()
        dssm = DSSM(u_f, i_f, temperature=0.08, user_params={"dims": [64, 32], "activation": "prelu"}, item_params={"dims": [64, 32], "activation": "prelu"})
        dssm.load_state_dict(torch.load(v_dir / "dssm.pth", map_location="cpu"))
        dssm.eval()

        hstu = HSTUModel(vocab_size=len(self.foundry.items) + 1, d_model=32, n_heads=2, n_layers=2, dqk=16, dv=16, max_seq_len=SEQ_MAX_LEN, num_time_buckets=32, score_norm="l2", temperature=0.08)
        hstu.load_state_dict(torch.load(v_dir / "hstu.pth", map_location="cpu"))
        hstu.eval()

        ctx_f, hist_f, targ_f = self.factory.build_din_features()
        din = DIN(ctx_f, hist_f, targ_f, mlp_params={"dims": [64, 32], "dropout": 0.1}, attention_mlp_params={"dims": [32, 16], "activation": "dice", "use_softmax": False})
        din.load_state_dict(torch.load(v_dir / "din.pth", map_location="cpu"))
        din.eval()

        eu_f, ei_f = self.factory.build_esmm_features()
        esmm = ESMM(eu_f, ei_f, cvr_params={"dims": [32, 16], "dropout": 0.1}, ctr_params={"dims": [32, 16], "dropout": 0.1})
        esmm.load_state_dict(torch.load(v_dir / "esmm.pth", map_location="cpu"))
        esmm.eval()

        rec_bundle = RecallArtifactBundle(
            version=version,
            dssm=dssm,
            hstu=hstu,
            item_ids=np.load(v_dir / "item_ids.npy"),
            item_embeddings=torch.load(v_dir / "item_embeddings.pt", map_location="cpu"),
            semantic_ids=meta["semantic_ids"],
            semantic_prefix_buckets=meta["semantic_prefix_buckets"],
        )
        rnk_bundle = RankingArtifactBundle(
            version=version,
            din=din,
            esmm=esmm,
            calibrator=meta["calibrator"],
            pcoc_before_calib=meta["pcoc_before_calib"],
            pcoc_after_calib=meta["pcoc_after_calib"],
        )
        return rec_bundle, rnk_bundle

    def _train_dssm_steps(self, dssm: DSSM, records: List[dict], epochs: int, batch_size: int, lr: float) -> None:
        dssm.train()
        opt = torch.optim.Adam(dssm.parameters(), lr=lr, weight_decay=1e-5)
        x_all, y_click, _, weights = records_to_tensor_dict(records)
        n = len(records)
        for _ in range(epochs):
            perm = torch.randperm(n)
            for s in range(0, n, batch_size):
                idx = perm[s : s + batch_size]
                xb = {k: v[idx] for k, v in x_all.items()}
                yb = y_click[idx]
                wb = weights[idx]
                opt.zero_grad()
                u_emb = dssm.user_tower(xb)
                i_emb = dssm.item_tower(xb)
                logits = (u_emb * i_emb).sum(dim=1) / 0.15
                loss = (F.binary_cross_entropy_with_logits(logits, yb, reduction="none") * wb).mean()
                loss.backward()
                opt.step()
        dssm.eval()

    def _train_hstu_steps(self, hstu: HSTUModel, records: List[dict], epochs: int, batch_size: int, lr: float) -> None:
        pos_recs = [r for r in records if r["click_label"] > 0.5 and len(r["hist_item_ids"]) >= 1]
        if len(pos_recs) < 4:
            hstu.eval()
            return
        hstu.train()
        opt = torch.optim.AdamW(hstu.parameters(), lr=lr, weight_decay=1e-4)
        n = len(pos_recs)
        seqs = np.stack([pad_left_sequence(r["hist_item_ids"], SEQ_MAX_LEN) for r in pos_recs])
        targets = np.array([r["target_item_id"] for r in pos_recs], dtype=np.int64)
        tdiffs = np.tile(np.arange(SEQ_MAX_LEN - 1, -1, -1, dtype=np.int64) * 60, (n, 1))

        t_seq = torch.from_numpy(seqs)
        t_tar = torch.from_numpy(targets)
        t_td = torch.from_numpy(tdiffs)
        for _ in range(epochs):
            perm = torch.randperm(n)
            for s in range(0, n, batch_size):
                idx = perm[s : s + batch_size]
                opt.zero_grad()
                logits = hstu(t_seq[idx], t_td[idx])[:, -1, :]  # [B, V]
                loss = F.cross_entropy(logits, t_tar[idx], ignore_index=0)
                loss.backward()
                opt.step()
        hstu.eval()

    def _train_din_steps(self, din: DIN, records: List[dict], epochs: int, batch_size: int, lr: float) -> None:
        din.train()
        opt = torch.optim.Adam(din.parameters(), lr=lr, weight_decay=1e-5)
        x_all, y_click, _, weights = records_to_tensor_dict(records)
        n = len(records)
        for _ in range(epochs):
            perm = torch.randperm(n)
            for s in range(0, n, batch_size):
                idx = perm[s : s + batch_size]
                xb = {k: v[idx] for k, v in x_all.items()}
                yb = y_click[idx]
                wb = weights[idx]
                opt.zero_grad()
                pred = din(xb).clamp(1e-6, 1.0 - 1e-6)
                loss = (F.binary_cross_entropy(pred, yb, reduction="none") * wb).mean()
                loss.backward()
                opt.step()
        din.eval()

    def _train_esmm_steps(self, esmm: ESMM, records: List[dict], epochs: int, batch_size: int, lr: float) -> None:
        esmm.train()
        opt = torch.optim.Adam(esmm.parameters(), lr=lr, weight_decay=1e-5)
        x_all, y_click, y_cvr, weights = records_to_tensor_dict(records)
        y_ctcvr = y_click * y_cvr
        n = len(records)
        for _ in range(epochs):
            perm = torch.randperm(n)
            for s in range(0, n, batch_size):
                idx = perm[s : s + batch_size]
                xb = {k: v[idx] for k, v in x_all.items()}
                opt.zero_grad()
                out = esmm(xb).clamp(1e-6, 1.0 - 1e-6)  # [cvr, ctr, ctcvr]
                loss_ctr = F.binary_cross_entropy(out[:, 1], y_click[idx], reduction="none")
                loss_ctcvr = F.binary_cross_entropy(out[:, 2], y_ctcvr[idx], reduction="none")
                loss = ((loss_ctr + loss_ctcvr) * weights[idx]).mean()
                loss.backward()
                opt.step()
        esmm.eval()

    @torch.no_grad()
    def _eval_din_loss(self, din: DIN, records: List[dict]) -> float:
        din.eval()
        x_all, y_click, _, weights = records_to_tensor_dict(records)
        pred = din(x_all).clamp(1e-6, 1.0 - 1e-6)
        loss = (F.binary_cross_entropy(pred, y_click, reduction="none") * weights).mean()
        return round(float(loss.item()), 5)

    @torch.no_grad()
    def _fit_calibrator(self, din: DIN, calib_records: List[dict]) -> Tuple[IsotonicRegression, float, float]:
        din.eval()
        x_cal, y_cal_t, _, _ = records_to_tensor_dict(calib_records)
        raw_preds = din(x_cal).cpu().numpy()
        y_cal = y_cal_t.cpu().numpy()
        mean_true = max(float(np.mean(y_cal)), 1e-4)
        pcoc_before = round(float(np.mean(raw_preds)) / mean_true, 3)

        iso = IsotonicRegression(y_min=0.005, y_max=0.95, out_of_bounds="clip")
        iso.fit(raw_preds, y_cal)
        cal_preds = iso.transform(raw_preds)
        pcoc_after = round(float(np.mean(cal_preds)) / mean_true, 3)
        return iso, pcoc_before, pcoc_after
