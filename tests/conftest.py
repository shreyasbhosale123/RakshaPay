"""Shared pytest fixtures. All test data is SYNTHETIC (see src/preprocessing/fixture.py)."""

import sys
from pathlib import Path

import pytest

# Make `import src...` work when pytest is run from the repository root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.preprocessing.cleaning import clean_transactions  # noqa: E402
from src.preprocessing.fixture import make_paysim_fixture  # noqa: E402


@pytest.fixture(scope="session")
def fixture_df():
    return make_paysim_fixture(n_rows=3000, fraud_rate=0.03, seed=7)


@pytest.fixture(scope="session")
def clean_df(fixture_df):
    df, _ = clean_transactions(fixture_df)
    return df
