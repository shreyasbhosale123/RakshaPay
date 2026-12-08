"""Tests for Module 1 (loader, schema, cleaning, features, split, report)."""

import numpy as np
import pandas as pd
import pytest

from src.preprocessing.cleaning import clean_transactions
from src.preprocessing.features import EXCLUDED_COLUMNS, build_features, feature_names
from src.preprocessing.fixture import make_paysim_fixture
from src.preprocessing.loader import count_data_rows, load_paysim
from src.preprocessing.report import summarise_dataset, write_dataset_report
from src.preprocessing.schema import PAYSIM_COLUMNS, SchemaError, validate_schema
from src.preprocessing.split import split_indices, split_overlap_report


def test_fixture_has_paysim_schema(fixture_df):
    assert list(fixture_df.columns) == PAYSIM_COLUMNS
    assert validate_schema(fixture_df) == []


def test_fixture_is_reproducible():
    a = make_paysim_fixture(500, seed=1)
    b = make_paysim_fixture(500, seed=1)
    pd.testing.assert_frame_equal(a, b)


def test_fixture_fraud_only_in_transfer_and_cash_out(fixture_df):
    assert set(fixture_df.loc[fixture_df.isFraud == 1, "type"]) <= {"TRANSFER", "CASH_OUT"}


def test_schema_rejects_missing_column(fixture_df):
    with pytest.raises(SchemaError):
        validate_schema(fixture_df.drop(columns=["amount"]))


def test_schema_rejects_non_binary_label(fixture_df):
    bad = fixture_df.copy()
    bad.loc[0, "isFraud"] = 5
    with pytest.raises(SchemaError):
        validate_schema(bad)


def test_cleaning_removes_dirty_rows():
    dirty = make_paysim_fixture(1000, seed=3, add_dirty_rows=True)  # 1000 + 5 duplicates + 3 bad rows
    clean, log = clean_transactions(dirty)
    assert log["rows_in"] == 1008
    assert log["removed_duplicates"] == 5
    assert log["removed_missing"] == 2
    assert log["removed_invalid"] == 1
    assert log["rows_out"] == len(clean) == 1000
    assert clean.isna().sum().sum() == 0


def test_cleaning_restrict_types(fixture_df):
    clean, log = clean_transactions(fixture_df, restrict_to_fraud_types=True)
    assert set(clean["type"]) <= {"TRANSFER", "CASH_OUT"}
    assert log["removed_non_fraud_types"] > 0


def test_features_exclude_target_and_rule_flag(clean_df):
    for fs in ("strict", "full_balances"):
        X, y = build_features(clean_df, fs)
        assert "isFraud" not in X.columns and "isFlaggedFraud" not in X.columns
        assert len(X) == len(y) == len(clean_df)
        assert np.isfinite(X.to_numpy()).all()


def test_strict_features_exclude_post_transaction_balances(clean_df):
    X, _ = build_features(clean_df, "strict")
    for raw_col in ("newbalanceOrig", "oldbalanceDest", "newbalanceDest", "nameOrig", "nameDest", "step"):
        assert raw_col not in X.columns
    assert not any("after" in c or "dest_balance" in c for c in X.columns)
    assert set(EXCLUDED_COLUMNS) >= {"isFraud", "isFlaggedFraud", "newbalanceOrig"}


def test_unknown_feature_set_raises():
    with pytest.raises(ValueError):
        feature_names("everything")


def test_stratified_split_is_disjoint_reproducible_and_stratified(clean_df):
    tr1, te1 = split_indices(clean_df, "stratified", 0.2, seed=11)
    tr2, te2 = split_indices(clean_df, "stratified", 0.2, seed=11)
    assert np.array_equal(tr1, tr2) and np.array_equal(te1, te2)
    assert len(np.intersect1d(tr1, te1)) == 0
    assert len(tr1) + len(te1) == len(clean_df)
    rep = split_overlap_report(clean_df, tr1, te1)
    assert abs(rep["train_fraud_rate"] - rep["test_fraud_rate"]) < 0.005
    assert rep["identical_rows_in_both"] == 0


def test_temporal_split_trains_on_past(clean_df):
    tr, te = split_indices(clean_df, "temporal", 0.2)
    assert clean_df["step"].iloc[tr].max() <= clean_df["step"].iloc[te].min()


def test_loader_samples_csv_reproducibly(tmp_path, fixture_df):
    path = tmp_path / "PS_fixture.csv"
    fixture_df.to_csv(path, index=False)
    assert count_data_rows(path) == len(fixture_df)
    a = load_paysim(path, sample_size=1000, seed=5)
    b = load_paysim(path, sample_size=1000, seed=5)
    pd.testing.assert_frame_equal(a, b)
    assert 800 < len(a) < 1200  # Bernoulli sampling gives approximately the requested size
    full = load_paysim(path, sample_size=None)
    assert len(full) == len(fixture_df)


def test_loader_missing_file_gives_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_paysim(tmp_path / "nope.csv")


def test_loader_rejects_non_paysim_csv(tmp_path):
    p = tmp_path / "other.csv"
    pd.DataFrame({"a": [1], "b": [2]}).to_csv(p, index=False)
    with pytest.raises(ValueError):
        load_paysim(p)


def test_report_written(tmp_path, fixture_df):
    clean, log = clean_transactions(fixture_df)
    s = summarise_dataset(fixture_df, clean, log, "test")
    assert s["fraud_rows"] == int(clean.isFraud.sum())
    assert s["fraud_outside_TRANSFER_CASH_OUT"] == 0
    j, m = write_dataset_report(s, tmp_path, is_fixture=True)
    assert j.exists() and "SYNTHETIC FIXTURE" in m.read_text(encoding="utf-8")
