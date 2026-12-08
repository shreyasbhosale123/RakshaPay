"""Tests for Module 2 (baselines and metrics)."""

import numpy as np
import pytest

from src.fraud_detection.baselines import train_and_evaluate
from src.fraud_detection.metrics import compute_metrics, plot_confusion, plot_curves
from src.preprocessing.features import build_features
from src.preprocessing.split import split_indices


def test_metrics_on_known_example():
    y = np.array([0, 0, 0, 1, 1])
    s = np.array([0.1, 0.2, 0.7, 0.8, 0.4])  # TP=1 (0.8), FP=1 (0.7), FN=1 (0.4)
    m = compute_metrics(y, s, threshold=0.5)
    assert m["confusion_matrix"] == {"tn": 2, "fp": 1, "fn": 1, "tp": 1}
    assert m["precision"] == pytest.approx(0.5)
    assert m["recall"] == pytest.approx(0.5)
    assert m["f1"] == pytest.approx(0.5)
    assert 0 <= m["pr_auc"] <= 1 and 0 <= m["roc_auc"] <= 1


def test_metrics_single_class_has_no_auc():
    m = compute_metrics(np.zeros(4), np.array([0.1, 0.2, 0.3, 0.4]))
    assert m["roc_auc"] is None and m["pr_auc"] is None


def test_baselines_train_and_beat_random(clean_df, tmp_path):
    X, y = build_features(clean_df)
    tr, te = split_indices(clean_df, "stratified", 0.25, seed=1)
    metrics, scores = train_and_evaluate(X.iloc[tr], y.iloc[tr], X.iloc[te], y.iloc[te], seed=1)
    assert set(metrics) == {"Logistic Regression", "Random Forest"}
    prevalence = y.iloc[te].mean()
    for name, m in metrics.items():
        # On the fixture both models must at least beat a random ranking.
        assert m["pr_auc"] > prevalence, name
        assert len(scores[name]) == len(te)
    paths = plot_curves({k: (y.iloc[te].to_numpy(), s) for k, s in scores.items()}, tmp_path)
    paths.append(plot_confusion(metrics["Random Forest"], "Random Forest", tmp_path))
    assert all(p.exists() for p in paths)


def test_baselines_reject_single_class(clean_df):
    X, y = build_features(clean_df)
    legit = y == 0
    with pytest.raises(ValueError):
        train_and_evaluate(X[legit], y[legit], X[legit], y[legit])
