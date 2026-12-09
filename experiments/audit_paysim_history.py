"""Streaming temporal account-history audit for the full PaySim CSV.

This script does NOT load the full transaction table or build a NetworkX graph.
It makes two chunked passes over data/raw/PS_*.csv (or *paysim*.csv):
1) Compute the exact 80th-percentile step cutoff used by the temporal split.
2) Count how often test senders/receivers appeared in any role in training.

Run from the RakshaPay project root:
    python -m experiments.audit_paysim_history
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUT = ROOT / "experiments" / "results" / "paysim_full_history_audit.json"
CHUNK_SIZE = 250_000
TEST_SIZE = 0.20


def find_csv() -> Path:
    candidates = sorted(RAW_DIR.glob("PS_*.csv")) + sorted(RAW_DIR.glob("*paysim*.csv"))
    if not candidates:
        raise FileNotFoundError(f"No PaySim CSV found in {RAW_DIR}")
    return candidates[0]


def weighted_order_statistic(counts: Counter[int], rank: int) -> int:
    seen = 0
    for value in sorted(counts):
        seen += counts[value]
        if seen > rank:
            return int(value)
    raise ValueError("Rank is outside the step distribution")


def main() -> int:
    path = find_csv()
    print(f"[audit] File: {path}")
    print(f"[audit] Chunk size: {CHUNK_SIZE:,}; no full NetworkX graph will be built")

    # Pass 1: compact step histogram; used to reproduce np.quantile(..., 0.8).
    step_counts: Counter[int] = Counter()
    total_rows = 0
    for chunk in pd.read_csv(path, usecols=["step"], dtype={"step": "int32"}, chunksize=CHUNK_SIZE):
        counts = chunk["step"].value_counts(sort=False)
        step_counts.update({int(k): int(v) for k, v in counts.items()})
        total_rows += len(chunk)

    if total_rows < 2:
        raise ValueError("Dataset is too small for an 80/20 temporal split")

    q_rank = (total_rows - 1) * (1.0 - TEST_SIZE)
    low_rank, high_rank = int(np.floor(q_rank)), int(np.ceil(q_rank))
    low_value = weighted_order_statistic(step_counts, low_rank)
    high_value = weighted_order_statistic(step_counts, high_rank)
    cutoff = low_value + (q_rank - low_rank) * (high_value - low_value)

    print(f"[audit] Rows: {total_rows:,}; temporal cutoff step: {cutoff:.6f}")

    # Pass 2: source file is ordered by step in PaySim. Check this to ensure
    # every training account has been collected before test rows are evaluated.
    seen_any: set[str] = set()
    seen_as_sender: set[str] = set()
    seen_as_receiver: set[str] = set()
    last_step = -1

    train_rows = test_rows = test_fraud = 0
    sender_any = sender_sender = sender_receiver = 0
    receiver_any = 0
    edges_both_seen = edges_at_least_one_seen = 0

    dtypes = {"step": "int32", "nameOrig": "string", "nameDest": "string", "isFraud": "int8"}
    for chunk in pd.read_csv(
        path,
        usecols=["step", "nameOrig", "nameDest", "isFraud"],
        dtype=dtypes,
        chunksize=CHUNK_SIZE,
    ):
        if len(chunk):
            min_step, max_step = int(chunk["step"].min()), int(chunk["step"].max())
            if min_step < last_step:
                raise RuntimeError(
                    "PaySim rows are not sorted by step; this streaming audit expects the original sorted file."
                )
            last_step = max_step

        train_mask = chunk["step"] <= cutoff
        tr = chunk.loc[train_mask]
        te = chunk.loc[~train_mask]

        # Add all train accounts in this chunk before checking test rows in it.
        if not tr.empty:
            orig = tr["nameOrig"].astype(str)
            dest = tr["nameDest"].astype(str)
            seen_as_sender.update(orig)
            seen_as_receiver.update(dest)
            seen_any.update(orig)
            seen_any.update(dest)
            train_rows += len(tr)

        if not te.empty:
            orig = te["nameOrig"].astype(str)
            dest = te["nameDest"].astype(str)
            sender_any += int(orig.isin(seen_any).sum())
            sender_sender += int(orig.isin(seen_as_sender).sum())
            sender_receiver += int(orig.isin(seen_as_receiver).sum())
            receiver_any += int(dest.isin(seen_any).sum())
            orig_seen = orig.isin(seen_any)
            dest_seen = dest.isin(seen_any)
            edges_both_seen += int((orig_seen & dest_seen).sum())
            edges_at_least_one_seen += int((orig_seen | dest_seen).sum())
            test_rows += len(te)
            test_fraud += int(te["isFraud"].sum())

    if test_rows == 0:
        raise RuntimeError("Temporal test split is empty")

    result = {
        "source_file": path.name,
        "method": "two-pass chunked audit; no full graph created",
        "test_size": TEST_SIZE,
        "temporal_cutoff_step": cutoff,
        "rows": {"total": total_rows, "fit_train": train_rows, "final_test": test_rows},
        "test_fraud_cases": test_fraud,
        "test_history_overlap_pct": {
            "sender_seen_anywhere_in_training": 100.0 * sender_any / test_rows,
            "sender_seen_as_prior_sender": 100.0 * sender_sender / test_rows,
            "sender_seen_as_prior_receiver": 100.0 * sender_receiver / test_rows,
            "receiver_seen_anywhere_in_training": 100.0 * receiver_any / test_rows,
            "both_endpoints_seen_in_training": 100.0 * edges_both_seen / test_rows,
            "at_least_one_endpoint_seen_in_training": 100.0 * edges_at_least_one_seen / test_rows,
        },
        "unique_training_accounts_any_role": len(seen_any),
        "unique_training_senders": len(seen_as_sender),
        "unique_training_receivers": len(seen_as_receiver),
        "interpretation_note": (
            "PaySim institution/account identifiers are synthetic. These overlap rates measure history "
            "availability under this temporal split; they are not evidence of real-bank account reuse."
        ),
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("[audit] Test account-history overlap:")
    for name, value in result["test_history_overlap_pct"].items():
        print(f"  {name}: {value:.3f}%")
    print(f"[audit] Train rows: {train_rows:,}; test rows: {test_rows:,}; test fraud: {test_fraud:,}")
    print(f"[audit] Saved: {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
