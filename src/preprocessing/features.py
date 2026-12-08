"""Feature engineering with explicit leakage control.

Every feature is listed in FEATURE_JUSTIFICATION with the reason it is allowed.
Every excluded column is listed in EXCLUDED_COLUMNS with the reason it is not.

Two feature sets exist:
  * "strict" (default): only information the sending institution knows at the
    moment the transaction is requested (type, amount, time of day, the sender's
    balance BEFORE the transaction, whether the receiver is a merchant).
  * "full_balances": strict + post-transaction balances and receiver balances.
    This is an ABLATION used to show how much PaySim's balance fields inflate
    scores. It is not the headline setting.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.preprocessing.schema import RULE_FLAG_COLUMN, TARGET_COLUMN

TYPE_ORDER = ["CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"]

FEATURE_JUSTIFICATION: dict[str, str] = {
    "amount_log": "log(1+amount). Known when the transaction is requested; log tames the heavy right tail.",
    "type_CASH_IN": "One-hot transaction type; type is chosen by the customer before execution.",
    "type_CASH_OUT": "One-hot transaction type.",
    "type_DEBIT": "One-hot transaction type.",
    "type_PAYMENT": "One-hot transaction type.",
    "type_TRANSFER": "One-hot transaction type.",
    "hour_sin": "sin of hour-of-day (step mod 24). Time is known at request time; cyclic encoding keeps 23h close to 0h.",
    "hour_cos": "cos of hour-of-day.",
    "orig_balance_before_log": "log(1+oldbalanceOrg): sender balance BEFORE the transaction, held by the sender's own bank.",
    "orig_balance_zero": "1 if the sender's balance before the transaction is 0.",
    "amount_to_balance": "log(1 + amount/(oldbalanceOrg+1)): how much of the balance is being moved. Uses pre-transaction values only. NOTE: strong in PaySim because simulated fraudsters drain accounts.",
    "dest_is_merchant": "1 if nameDest starts with 'M'. The prefix is visible at request time; the raw id is not used.",
}

FULL_BALANCE_EXTRA: dict[str, str] = {
    "orig_balance_after_log": "log(1+newbalanceOrig) - POST-transaction value (ablation only).",
    "dest_balance_before_log": "log(1+oldbalanceDest) - receiver's balance, normally held by ANOTHER institution (ablation only).",
    "dest_balance_after_log": "log(1+newbalanceDest) - POST-transaction receiver balance (ablation only).",
    "orig_balance_error": "oldbalanceOrg - amount - newbalanceOrig. Captures simulator bookkeeping inconsistencies (ablation only).",
    "dest_balance_error": "oldbalanceDest + amount - newbalanceDest (ablation only).",
}

EXCLUDED_COLUMNS: dict[str, str] = {
    TARGET_COLUMN: "This is the label we predict.",
    RULE_FLAG_COLUMN: "Output of PaySim's built-in rule (TRANSFER > 200,000). It is derived from fraud logic, so using it would mean learning an existing detector, and in PaySim every flagged row is fraud.",
    "nameOrig": "Raw account id: high-cardinality identifier; a model would memorise ids instead of behaviour.",
    "nameDest": "Raw account id (only the M/C prefix is used).",
    "step": "Raw absolute time: with a random split it lets the model learn simulation-specific time windows. Only hour-of-day is used.",
    "newbalanceOrig": "Post-transaction state; in PaySim it is also affected by simulator bookkeeping that differs for fraud rows. Excluded from 'strict'.",
    "oldbalanceDest": "Receiver balance held by the receiving institution; missing (0) for merchants; excluded from 'strict'.",
    "newbalanceDest": "Post-transaction receiver state; excluded from 'strict'.",
}

FEATURE_SETS = ("strict", "full_balances")


def feature_names(feature_set: str = "strict") -> list[str]:
    if feature_set not in FEATURE_SETS:
        raise ValueError(f"feature_set must be one of {FEATURE_SETS}, got {feature_set!r}")
    names = list(FEATURE_JUSTIFICATION)
    if feature_set == "full_balances":
        names += list(FEATURE_BALANCE_KEYS)
    return names


FEATURE_BALANCE_KEYS = list(FULL_BALANCE_EXTRA)


def build_features(df: pd.DataFrame, feature_set: str = "strict") -> tuple[pd.DataFrame, pd.Series]:
    """Return (X, y). X contains only engineered numeric features.

    All transformations are row-wise (no statistics computed over the dataset),
    so building features before splitting cannot leak test information.
    Scaling, which DOES use dataset statistics, is done later inside model
    pipelines that are fit on the training split only.
    """
    names = feature_names(feature_set)
    X = pd.DataFrame(index=df.index)
    X["amount_log"] = np.log1p(df["amount"].astype(float))
    for t in TYPE_ORDER:
        X[f"type_{t}"] = (df["type"] == t).astype(float)
    hour = (df["step"].astype(int) % 24).astype(float)
    X["hour_sin"] = np.sin(2 * np.pi * hour / 24)
    X["hour_cos"] = np.cos(2 * np.pi * hour / 24)
    old_org = df["oldbalanceOrg"].astype(float)
    X["orig_balance_before_log"] = np.log1p(old_org)
    X["orig_balance_zero"] = (old_org == 0).astype(float)
    X["amount_to_balance"] = np.log1p(df["amount"].astype(float) / (old_org + 1.0))
    X["dest_is_merchant"] = df["nameDest"].astype(str).str.startswith("M").astype(float)

    if feature_set == "full_balances":
        X["orig_balance_after_log"] = np.log1p(df["newbalanceOrig"].astype(float))
        X["dest_balance_before_log"] = np.log1p(df["oldbalanceDest"].astype(float))
        X["dest_balance_after_log"] = np.log1p(df["newbalanceDest"].astype(float))
        X["orig_balance_error"] = old_org - df["amount"] - df["newbalanceOrig"]
        X["dest_balance_error"] = df["oldbalanceDest"] + df["amount"] - df["newbalanceDest"]

    # Defensive check: the label and the rule flag must never become features.
    assert TARGET_COLUMN not in X.columns and RULE_FLAG_COLUMN not in X.columns
    y = df[TARGET_COLUMN].astype(int)
    return X[names], y
