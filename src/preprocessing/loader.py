"""Dataset loader for PaySim with laptop-friendly sampling.

The full PaySim CSV has ~6.3 million rows (about 470 MB). Loading it with all
string columns can need well over 1 GB of RAM, so we read it in chunks and keep
a reproducible random sample of rows.

Why random sampling and not `nrows`? The file is ordered by `step` (time).
Taking the first N rows would only cover the first few simulated days, which
biases the sample.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import DATA_RAW_DIR
from src.preprocessing.schema import PAYSIM_COLUMNS, validate_schema

_DTYPES = {
    "step": "int32", "type": "category", "amount": "float64", "nameOrig": "string",
    "oldbalanceOrg": "float64", "newbalanceOrig": "float64", "nameDest": "string",
    "oldbalanceDest": "float64", "newbalanceDest": "float64",
    "isFraud": "int8", "isFlaggedFraud": "int8",
}


def find_paysim_csv(search_dir: Path = DATA_RAW_DIR) -> Path:
    """Locate the PaySim CSV inside data/raw.

    Accepts the original Kaggle file name (PS_*.csv) or any file containing
    'paysim' in its name.
    """
    candidates = sorted(search_dir.glob("PS_*.csv")) + sorted(search_dir.glob("*paysim*.csv"))
    if not candidates:
        raise FileNotFoundError(
            f"No PaySim CSV found in {search_dir}. Download it from Kaggle "
            "(dataset 'ealaxi/paysim1') and place the CSV in data/raw/, "
            "or run with --fixture to use the synthetic test fixture."
        )
    return candidates[0]


def count_data_rows(path: Path) -> int:
    """Count data rows (excluding the header) without loading the file into pandas."""
    with open(path, "rb") as fh:
        n_lines = sum(chunk.count(b"\n") for chunk in iter(lambda: fh.read(1 << 20), b""))
    # If the file does not end with a newline, the last row has no '\n'.
    with open(path, "rb") as fh:
        fh.seek(0, 2)
        if fh.tell() > 0:
            fh.seek(-1, 2)
            if fh.read(1) != b"\n":
                n_lines += 1
    return max(n_lines - 1, 0)


def load_paysim(
    path: Path | str | None = None,
    sample_size: int | None = 200_000,
    seed: int = 42,
    chunksize: int = 500_000,
) -> pd.DataFrame:
    """Load PaySim (or a sample of it) and validate the schema.

    sample_size=None loads every row. Otherwise each chunk keeps each row with
    probability sample_size / total_rows (Bernoulli sampling), so the result
    has *approximately* sample_size rows and the same class ratio in
    expectation. The same seed always gives the same sample.
    """
    csv_path = Path(path) if path is not None else find_paysim_csv()
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset file not found: {csv_path}")

    header = pd.read_csv(csv_path, nrows=0).columns.tolist()
    missing = [c for c in PAYSIM_COLUMNS if c not in header]
    if missing:
        raise ValueError(f"{csv_path.name} is not a PaySim file; missing columns {missing}")

    reader = pd.read_csv(csv_path, usecols=PAYSIM_COLUMNS, dtype=_DTYPES, chunksize=chunksize)
    if sample_size is None:
        df = pd.concat(reader, ignore_index=True)
    else:
        if sample_size <= 0:
            raise ValueError("sample_size must be positive or None")
        total = count_data_rows(csv_path)
        keep_prob = min(1.0, sample_size / max(total, 1))
        rng = np.random.default_rng(seed)
        parts = [chunk[rng.random(len(chunk)) < keep_prob] for chunk in reader]
        df = pd.concat(parts, ignore_index=True)

    df["type"] = df["type"].astype(str)
    df["nameOrig"] = df["nameOrig"].astype(object)
    df["nameDest"] = df["nameDest"].astype(object)
    validate_schema(df)
    return df
