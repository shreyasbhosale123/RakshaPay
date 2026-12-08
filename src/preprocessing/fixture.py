"""Synthetic PaySim-shaped TEST FIXTURE.

!!! THIS IS NOT REAL DATA AND NOT THE PAYSIM DATASET !!!

It only copies PaySim's column layout and a few publicly described patterns
(fraud only in TRANSFER/CASH_OUT, fraudsters tend to empty the victim account,
merchant ids start with "M", most sender ids appear once). It exists so that
unit tests and the demo pipeline can run on a laptop without downloading the
470 MB dataset. Any metric computed on this fixture says nothing about real
fraud-detection performance.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

FIXTURE_TAG = "SYNTHETIC FIXTURE - NOT REAL DATA"

# Approximate PaySim type mix (rounded, used only to make the fixture look plausible).
_TYPE_PROBS = {"CASH_OUT": 0.35, "PAYMENT": 0.34, "CASH_IN": 0.22, "TRANSFER": 0.083, "DEBIT": 0.007}


def make_paysim_fixture(
    n_rows: int = 20_000,
    fraud_rate: float = 0.01,
    seed: int = 42,
    add_dirty_rows: bool = False,
) -> pd.DataFrame:
    """Generate a PaySim-shaped DataFrame.

    fraud_rate is deliberately higher than PaySim's (~0.13%) so that small
    fixtures still contain enough positives for tests.
    add_dirty_rows inserts duplicates / missing values / a negative amount so
    the cleaning step can be tested.
    """
    if n_rows < 100:
        raise ValueError("n_rows must be at least 100")
    rng = np.random.default_rng(seed)

    types = rng.choice(list(_TYPE_PROBS), size=n_rows, p=list(_TYPE_PROBS.values()))
    step = rng.integers(1, 745, size=n_rows)

    # Most senders are unique (as in PaySim); receivers come from a smaller pool.
    n_customers_dest = max(50, n_rows // 8)
    n_merchants = max(50, n_rows // 5)
    name_orig = np.array([f"C{1_000_000_000 + i}" for i in rng.permutation(n_rows * 2)[:n_rows]])
    name_orig[rng.random(n_rows) < 0.02] = name_orig[0]  # a few repeat senders
    dest_c = np.array([f"C{2_000_000_000 + i}" for i in range(n_customers_dest)])
    dest_m = np.array([f"M{3_000_000_000 + i}" for i in range(n_merchants)])
    is_merchant_type = types == "PAYMENT"
    name_dest = np.where(
        is_merchant_type,
        dest_m[rng.integers(0, n_merchants, n_rows)],
        dest_c[rng.integers(0, n_customers_dest, n_rows)],
    )

    old_org = np.round(rng.lognormal(mean=9.0, sigma=2.0, size=n_rows), 2)
    old_org[rng.random(n_rows) < 0.3] = 0.0  # many PaySim senders start at 0
    amount = np.round(rng.lognormal(mean=10.0, sigma=1.3, size=n_rows), 2)

    # Fraud only among TRANSFER / CASH_OUT.
    eligible = np.isin(types, ["TRANSFER", "CASH_OUT"])
    p_fraud = np.where(eligible, fraud_rate / eligible.mean(), 0.0)
    is_fraud = (rng.random(n_rows) < p_fraud).astype(int)

    fraud_idx = np.flatnonzero(is_fraud)
    # Fraudsters usually drain the account (80%), sometimes not (noise so it is not trivially separable).
    drains = rng.random(fraud_idx.size) < 0.8
    old_org[fraud_idx] = np.maximum(old_org[fraud_idx], rng.lognormal(11, 1.0, fraud_idx.size))
    amount[fraud_idx] = np.where(drains, old_org[fraud_idx], amount[fraud_idx])
    # Some legitimate transactions also drain the account.
    legit_drain = (~is_fraud.astype(bool)) & (rng.random(n_rows) < 0.05) & (old_org > 0)
    amount[legit_drain] = old_org[legit_drain]

    credit = types == "CASH_IN"
    new_orig = np.where(credit, old_org + amount, np.maximum(old_org - amount, 0.0))
    old_dest = np.round(rng.lognormal(10, 2.0, n_rows), 2)
    old_dest[is_merchant_type] = 0.0
    new_dest = np.where(is_merchant_type, 0.0, np.where(credit, np.maximum(old_dest - amount, 0), old_dest + amount))

    flagged = ((types == "TRANSFER") & (amount > 200_000) & (is_fraud == 1) & (rng.random(n_rows) < 0.05)).astype(int)

    df = pd.DataFrame({
        "step": step, "type": types, "amount": amount, "nameOrig": name_orig,
        "oldbalanceOrg": old_org, "newbalanceOrig": np.round(new_orig, 2), "nameDest": name_dest,
        "oldbalanceDest": old_dest, "newbalanceDest": np.round(new_dest, 2),
        "isFraud": is_fraud, "isFlaggedFraud": flagged,
    }).sort_values("step", kind="stable").reset_index(drop=True)

    if add_dirty_rows:
        dup = df.iloc[:5].copy()
        bad = df.iloc[5:8].copy()
        bad = bad.astype({"amount": "float64"})
        bad.loc[bad.index[0], "amount"] = np.nan
        bad.loc[bad.index[1], "nameDest"] = None
        bad.loc[bad.index[2], "amount"] = -10.0
        df = pd.concat([df, dup, bad], ignore_index=True)

    df.attrs["fixture"] = FIXTURE_TAG
    return df
