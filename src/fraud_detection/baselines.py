"""Module 2 - conventional (non-graph, non-federated) fraud detection baselines.

Logistic Regression: simple linear model, easy to explain, gives probabilities.
Random Forest: many decision trees voting; captures non-linear rules such as
"TRANSFER and amount equals the whole balance".

Both use class weighting because fraud is rare. Scaling for Logistic
Regression is inside a Pipeline, so the scaler is fit on training data only.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.fraud_detection.metrics import compute_metrics


def make_models(seed: int = 42) -> dict[str, object]:
    return {
        "Logistic Regression": Pipeline([
            ("scale", StandardScaler()),
            ("clf", LogisticRegression(class_weight="balanced", max_iter=2000, random_state=seed)),
        ]),
        "Random Forest": RandomForestClassifier(
            n_estimators=200, max_depth=12, min_samples_leaf=2,
            class_weight="balanced_subsample", n_jobs=-1, random_state=seed,
        ),
    }


def train_and_evaluate(
    X_train: pd.DataFrame, y_train: pd.Series, X_test: pd.DataFrame, y_test: pd.Series, seed: int = 42
) -> tuple[dict[str, dict], dict[str, np.ndarray]]:
    """Fit each baseline on the training split and evaluate on the test split.

    Returns (metrics_by_model, test_scores_by_model).
    """
    if y_train.nunique() < 2:
        raise ValueError("Training data has only one class; increase sample_size")
    metrics, scores = {}, {}
    for name, model in make_models(seed).items():
        model.fit(X_train, y_train)
        s = model.predict_proba(X_test)[:, 1]
        metrics[name] = compute_metrics(y_test.to_numpy(), s)
        scores[name] = s
    return metrics, scores


def random_forest_importances(model: RandomForestClassifier, feature_names: list[str]) -> dict[str, float]:
    return dict(sorted(zip(feature_names, map(float, model.feature_importances_)), key=lambda kv: -kv[1]))
