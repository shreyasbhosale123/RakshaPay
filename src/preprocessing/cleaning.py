"""Data cleaning for PaySim-style transactions.

Each step records how many rows it removed, so the dataset report can show
exactly what happened to the data.
"""

from __future__ import annotations

import pandas as pd

from src.preprocessing.schema import FRAUD_TYPES, PAYSIM_COLUMNS, VALID_TYPES


def clean_transactions(df: pd.DataFrame, restrict_to_fraud_types: bool = False) -> tuple[pd.DataFrame, dict]:
    """Return (clean_df, log) where log counts rows removed at each step."""
    log: dict[str, int] = {"rows_in": int(len(df))}
    out = df[PAYSIM_COLUMNS].copy()

    # 1. Normalise transaction type text (e.g. 'cash-out ' -> 'CASH_OUT').
    out["type"] = out["type"].astype(str).str.strip().str.upper().str.replace("-", "_", regex=False)

    # 2. Remove exact duplicate rows (same values in every column).
    before = len(out)
    out = out.drop_duplicates()
    log["removed_duplicates"] = before - len(out)

    # 3. Remove rows with missing values in any required column.
    before = len(out)
    out = out.dropna(subset=PAYSIM_COLUMNS)
    log["removed_missing"] = before - len(out)

    # 4. Remove impossible values: negative amounts/balances or unknown types.
    before = len(out)
    money_cols = ["amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", "newbalanceDest"]
    valid = (out[money_cols] >= 0).all(axis=1) & out["type"].isin(VALID_TYPES)
    out = out[valid]
    log["removed_invalid"] = before - len(out)

    # 5. Optional: keep only the types in which PaySim fraud can occur.
    if restrict_to_fraud_types:
        before = len(out)
        out = out[out["type"].isin(FRAUD_TYPES)]
        log["removed_non_fraud_types"] = before - len(out)

    out["isFraud"] = out["isFraud"].astype(int)
    out["isFlaggedFraud"] = out["isFlaggedFraud"].astype(int)
    out = out.reset_index(drop=True)
    log["rows_out"] = int(len(out))
    return out, log
