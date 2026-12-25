"""Centralized ports and hyperparameter configuration for the CosmosArena gRPC microservice mesh."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS_ROOT = PROJECT_ROOT / "artifacts"

# Dedicated gRPC microservice TCP ports (100% real loopback TCP + Protobuf wire serialization)
HOST = "127.0.0.1"
FEATURE_STORE_PORT = 50051
RECALL_PORT = 50052
RANKING_PORT = 50053
AD_AUCTION_PORT = 50054
ONLINE_TRAINER_PORT = 50055

# Thin Edge BFF Web & SSE Cockpit port
BFF_WEB_PORT = 8080

# Sequence & Online Learning parameters
SEQ_MAX_LEN = 12
EMBED_DIM = 16
INCREMENTAL_INTERVAL_SEC = 60
