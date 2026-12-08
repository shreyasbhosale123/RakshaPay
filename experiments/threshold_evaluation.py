"""Chronological validation-based threshold evaluation for RakshaPay Module 2.

Run from the RakshaPay repository root:
    python -m experiments.threshold_evaluation

The final temporal test partition is not used to select the threshold.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from sklearn.metrics import precision_recall_curve

from src.fraud_detection.baselines import make_models
from src.fraud_detection.metrics import compute_metrics
from src.preprocessing.cleaning import clean_transactions
from src.preprocessing.features import build_features
from src.preprocessing.loader import load_paysim
from src.preprocessing.split import split_indices


SEED = 42
SAMPLE_SIZE = 200_000
TEST_SIZE = 0.20
TRAIN_FIT_FRACTION = 0.80
OUTPUT_DIR = Path("experiments/results/paysim_200000_strict_temporal_seed42")


def choose_f1_threshold(y_true: np.ndarray, y_scores: np.ndarray) -> tuple[float, float]:
    """Select threshold maximizing F1 using validation scores only."""
    precision, recall, thresholds = precision_recall_curve(y_true, y_scores)
    if len(thresholds) == 0:
        raise ValueError("Validation set does not contain enough score variation to select a threshold.")

    precision = precision[:-1]
    recall = recall[:-1]
    f1 = 2 * precision * recall / np.maximum(precision + recall, 1e-12)
    best_index = int(np.nanargmax(f1))
    return float(thresholds[best_index]), float(f1[best_index])


def main() -> None:
    print("[threshold] Loading the same reproducible PaySim sample...")
    raw = load_paysim(sample_size=SAMPLE_SIZE, seed=SEED)
    clean, _ = clean_transactions(raw)
    X, y = build_features(clean, "strict")

    # Preserve the original chronological 80% train / 20% final-test boundary.
    train_idx, test_idx = split_indices(
        clean, strategy="temporal", test_size=TEST_SIZE, seed=SEED
    )

    # Split the original training period chronologically into fit and validation.
    train_steps = clean.iloc[train_idx]["step"].to_numpy()
    unique_steps = np.sort(np.unique(train_steps))
    validation_start_pos = int(np.floor(len(unique_steps) * TRAIN_FIT_FRACTION))
    validation_start_pos = min(max(validation_start_pos, 1), len(unique_steps) - 1)
    validation_start_step = unique_steps[validation_start_pos]

    fit_idx = train_idx[train_steps < validation_start_step]
    validation_idx = train_idx[train_steps >= validation_start_step]

    y_fit = y.iloc[fit_idx].to_numpy()
    y_validation = y.iloc[validation_idx].to_numpy()
    y_test = y.iloc[test_idx].to_numpy()

    if len(np.unique(y_fit)) < 2:
        raise ValueError("Fit partition contains only one class. Increase the sample size.")
    if len(np.unique(y_validation)) < 2:
        raise ValueError("Validation partition contains only one class. Increase the sample size.")
    if len(np.unique(y_test)) < 2:
        raise ValueError("Test partition contains only one class. Increase the sample size.")

    # Train once on the earlier period. Validation chooses the threshold;
    # the later final-test period is used only for final evaluation.
    model = make_models(seed=SEED)["Random Forest"]
    model.fit(X.iloc[fit_idx], y_fit)

    validation_scores = model.predict_proba(X.iloc[validation_idx])[:, 1]
    selected_threshold, validation_best_f1 = choose_f1_threshold(
        y_validation, validation_scores
    )

    test_scores = model.predict_proba(X.iloc[test_idx])[:, 1]
    result = {
        "model": "Random Forest",
        "method": "Chronological fit / validation / final-test split",
        "sample_size_requested": SAMPLE_SIZE,
        "seed": SEED,
        "validation_start_step": int(validation_start_step),
        "rows": {
            "fit": int(len(fit_idx)),
            "validation": int(len(validation_idx)),
            "final_test": int(len(test_idx)),
        },
        "fraud_cases": {
            "fit": int(y_fit.sum()),
            "validation": int(y_validation.sum()),
            "final_test": int(y_test.sum()),
        },
        "threshold_selection": {
            "criterion": "maximum F1 on validation set",
            "selected_threshold": selected_threshold,
            "validation_best_f1": validation_best_f1,
        },
        "final_test_metrics_at_default_threshold_0_5": compute_metrics(
            y_test, test_scores, threshold=0.5
        ),
        "final_test_metrics_at_validation_selected_threshold": compute_metrics(
            y_test, test_scores, threshold=selected_threshold
        ),
        "important_note": (
            "The validation set selected the threshold. The final test set was not "
            "used for threshold selection. This threshold experiment uses a model "
            "trained on the earlier fit partition, so compare it cautiously with "
            "the original baseline model trained on the full outer training partition."
        ),
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "threshold_evaluation.json"
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print("\n[threshold] Validation-selected threshold:", round(selected_threshold, 6))
    print("[threshold] Validation best F1:", round(validation_best_f1, 4))
    print("\n[threshold] Final test, default threshold 0.5:")
    print(json.dumps(result["final_test_metrics_at_default_threshold_0_5"], indent=2))
    print("\n[threshold] Final test, validation-selected threshold:")
    print(json.dumps(result["final_test_metrics_at_validation_selected_threshold"], indent=2))
    print(f"\n[threshold] Saved: {output_path}")


if __name__ == "__main__":
    main()
