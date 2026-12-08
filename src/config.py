"""Central configuration for the RakshaPay Phase-I prototype.

All paths are relative to the repository root and built with pathlib, so the
same code runs on Windows and Linux. Values can be overridden from the command
line (see experiments/run_phase1.py) or by editing configs/default.json.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

# Repository root = two levels above this file (src/config.py -> repo root).
REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = REPO_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = REPO_ROOT / "data" / "processed"
RESULTS_DIR = REPO_ROOT / "experiments" / "results"
DEFAULT_CONFIG_FILE = REPO_ROOT / "configs" / "default.json"


@dataclass
class Phase1Config:
    """Settings shared by all Phase-I modules."""

    # --- data ---
    data_path: str | None = None          # path to the PaySim CSV; None = auto-detect in data/raw
    sample_size: int | None = 200_000     # rows to sample from PaySim; None = use every row
    use_fixture: bool = False             # True = use the synthetic test fixture instead of PaySim
    fixture_rows: int = 20_000            # size of the synthetic fixture
    feature_set: str = "strict"           # "strict" (default) or "full_balances" (leakage ablation)
    restrict_to_fraud_types: bool = False  # keep only TRANSFER and CASH_OUT rows

    # --- splitting ---
    test_size: float = 0.2
    split_strategy: str = "stratified"    # "stratified" (random, label-stratified) or "temporal"
    seed: int = 42

    # --- graph ---
    graph_max_edges: int = 50_000         # cap on transactions placed into the NetworkX graph

    # --- federated learning ---
    num_clients: int = 3
    partition_strategy: str = "dirichlet"  # "iid" or "dirichlet" (label-skew non-IID)
    dirichlet_alpha: float = 0.5
    fl_rounds: int = 10
    local_epochs: int = 2
    batch_size: int = 512
    learning_rate: float = 0.01

    # --- GNN feasibility ---
    gnn_epochs: int = 30
    gnn_hidden: int = 32

    extra: dict = field(default_factory=dict)

    @classmethod
    def from_json(cls, path: Path) -> "Phase1Config":
        """Load settings from a JSON file; unknown keys raise an error."""
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        known = set(cls.__dataclass_fields__)
        unknown = set(raw) - known
        if unknown:
            raise ValueError(f"Unknown config keys in {path}: {sorted(unknown)}")
        return cls(**raw)

    def to_dict(self) -> dict:
        return asdict(self)
