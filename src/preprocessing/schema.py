"""PaySim schema definition and validation.

The column names below are the exact header of the public PaySim CSV
(Kaggle dataset "ealaxi/paysim1", file PS_20174392719_1491204439457_log.csv).
Note the original spelling: the sender's old balance is ``oldbalanceOrg`` but
the new balance is ``newbalanceOrig``. We keep the original names so the real
file loads without renaming.
"""

from __future__ import annotations

import pandas as pd

# column name -> expected kind ("int", "float", "str")
PAYSIM_SCHEMA: dict[str, str] = {
    "step": "int",            # simulated hour (1 step = 1 hour, 744 steps = 30 days)
    "type": "str",            # CASH_IN, CASH_OUT, DEBIT, PAYMENT, TRANSFER
    "amount": "float",
    "nameOrig": "str",        # sender account id (prefix C = customer)
    "oldbalanceOrg": "float",  # sender balance before the transaction
    "newbalanceOrig": "float",  # sender balance after the transaction
    "nameDest": "str",        # receiver id (prefix C = customer, M = merchant)
    "oldbalanceDest": "float",  # receiver balance before (not available for merchants)
    "newbalanceDest": "float",  # receiver balance after (not available for merchants)
    "isFraud": "int",         # TARGET LABEL: 1 = transaction made by a simulated fraud agent
    "isFlaggedFraud": "int",  # output of PaySim's own rule (TRANSFER > 200,000). NEVER a feature.
}

PAYSIM_COLUMNS: list[str] = list(PAYSIM_SCHEMA)
TARGET_COLUMN = "isFraud"
RULE_FLAG_COLUMN = "isFlaggedFraud"
VALID_TYPES: set[str] = {"CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"}
# Only these types contain fraud in PaySim (fraud = take over account -> TRANSFER -> CASH_OUT).
FRAUD_TYPES: set[str] = {"TRANSFER", "CASH_OUT"}


class SchemaError(ValueError):
    """Raised when a DataFrame does not match the PaySim schema."""


def validate_schema(df: pd.DataFrame) -> list[str]:
    """Check columns, kinds and value ranges.

    Returns a list of *warnings* (non-fatal issues). Raises SchemaError for
    problems that would make the rest of the pipeline wrong.
    """
    missing = [c for c in PAYSIM_COLUMNS if c not in df.columns]
    if missing:
        raise SchemaError(f"Missing PaySim columns: {missing}. Found: {list(df.columns)}")

    warnings: list[str] = []
    extra = [c for c in df.columns if c not in PAYSIM_SCHEMA]
    if extra:
        warnings.append(f"Extra columns ignored: {extra}")

    for col, kind in PAYSIM_SCHEMA.items():
        series = df[col]
        if kind in ("int", "float") and not pd.api.types.is_numeric_dtype(series):
            raise SchemaError(f"Column '{col}' should be numeric but has dtype {series.dtype}")

    labels = set(df[TARGET_COLUMN].dropna().unique().tolist())
    if not labels.issubset({0, 1}):
        raise SchemaError(f"'{TARGET_COLUMN}' must be 0/1, found values {sorted(labels)}")

    unknown_types = set(df["type"].dropna().unique()) - VALID_TYPES
    if unknown_types:
        warnings.append(f"Unknown transaction types: {sorted(unknown_types)}")

    if (df["amount"] < 0).any():
        warnings.append("Negative amounts present (will be removed during cleaning)")

    return warnings
