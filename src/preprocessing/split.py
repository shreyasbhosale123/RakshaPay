"""Train/test splitting without leakage.

* stratified: random split that keeps the fraud ratio equal in train and test
  (required by the Phase-I brief; reproducible through the seed).
* temporal:   train on earlier steps, test on later steps. Closer to deployment
  (you can only train on the past). Provided as an option for later experiments.

Split BEFORE fitting anything that learns from data (scalers, models,
graph-derived node features). This module also reports overlap statistics so
the report can state how many accounts appear on both sides.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split


def split_indices(
    df: pd.DataFrame,
    strategy: str = "stratified",
    test_size: float = 0.2,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (train_idx, test_idx) as positional index arrays."""
    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1")
    idx = np.arange(len(df))
    y = df["isFraud"].to_numpy()

    if strategy == "stratified":
        if y.sum() < 2:
            raise ValueError("Need at least 2 fraud rows for a stratified split; increase sample_size")
        train_idx, test_idx = train_test_split(idx, test_size=test_size, random_state=seed, stratify=y)
    elif strategy == "temporal":
        cutoff = np.quantile(df["step"].to_numpy(), 1 - test_size)
        train_idx = idx[df["step"].to_numpy() <= cutoff]
        test_idx = idx[df["step"].to_numpy() > cutoff]
        if len(test_idx) == 0 or len(train_idx) == 0:
            raise ValueError("Temporal split produced an empty side; check the step distribution")
    else:
        raise ValueError(f"Unknown split strategy {strategy!r}")
    return np.sort(train_idx), np.sort(test_idx)


def split_overlap_report(df: pd.DataFrame, train_idx: np.ndarray, test_idx: np.ndarray) -> dict:
    """Describe what the two sides share (useful for spotting leakage)."""
    tr, te = df.iloc[train_idx], df.iloc[test_idx]
    tr_acc = set(tr["nameOrig"]) | set(tr["nameDest"])
    te_acc = set(te["nameOrig"]) | set(te["nameDest"])
    shared_rows = pd.merge(tr, te, how="inner", on=list(df.columns)).shape[0]
    return {
        "train_rows": int(len(tr)),
        "test_rows": int(len(te)),
        "train_fraud_rate": float(tr["isFraud"].mean()),
        "test_fraud_rate": float(te["isFraud"].mean()),
        "identical_rows_in_both": int(shared_rows),
        "test_accounts_also_in_train": int(len(te_acc & tr_acc)),
        "test_accounts_total": int(len(te_acc)),
    }
