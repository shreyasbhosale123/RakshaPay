"""Evaluation metrics and plots for imbalanced fraud detection.

Accuracy alone is misleading: if 0.13% of rows are fraud, a model that always
says "legitimate" is 99.87% accurate and catches nothing. We therefore report
precision, recall, F1, PR-AUC (average precision), ROC-AUC and the confusion
matrix.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files only; no window needed (works on servers and Windows)
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)


def compute_metrics(y_true: np.ndarray, y_score: np.ndarray, threshold: float = 0.5) -> dict:
    """y_score = predicted fraud probability. Returns JSON-serialisable metrics."""
    y_true = np.asarray(y_true).astype(int)
    y_score = np.asarray(y_score, dtype=float)
    y_pred = (y_score >= threshold).astype(int)
    both_classes = len(np.unique(y_true)) == 2
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "threshold": threshold,
        "n": int(len(y_true)),
        "positives": int(y_true.sum()),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        # PR-AUC is the key headline metric for rare-positive problems.
        "pr_auc": float(average_precision_score(y_true, y_score)) if both_classes else None,
        "roc_auc": float(roc_auc_score(y_true, y_score)) if both_classes else None,
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "prevalence": float(y_true.mean()),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "classification_report": classification_report(
            y_true, y_pred, labels=[0, 1], target_names=["legit", "fraud"], zero_division=0, output_dict=True
        ),
    }


def save_json(obj: dict, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2), encoding="utf-8")
    return path


def plot_curves(results: dict[str, tuple[np.ndarray, np.ndarray]], out_dir: Path, title_note: str = "") -> list[Path]:
    """results maps model name -> (y_true, y_score). Saves PR and ROC curves."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []

    fig, ax = plt.subplots(figsize=(6, 5))
    for name, (y, s) in results.items():
        p, r, _ = precision_recall_curve(y, s)
        ax.plot(r, p, label=f"{name} (AP={average_precision_score(y, s):.3f})")
    prevalence = float(np.mean(next(iter(results.values()))[0]))
    ax.axhline(prevalence, ls="--", c="grey", lw=1, label=f"random ({prevalence:.4f})")
    ax.set(xlabel="Recall", ylabel="Precision", title=f"Precision-Recall {title_note}".strip())
    ax.legend(fontsize=8)
    fig.tight_layout()
    paths.append(out_dir / "pr_curve.png")
    fig.savefig(paths[-1], dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 5))
    for name, (y, s) in results.items():
        f, t, _ = roc_curve(y, s)
        ax.plot(f, t, label=f"{name} (AUC={roc_auc_score(y, s):.3f})")
    ax.plot([0, 1], [0, 1], ls="--", c="grey", lw=1)
    ax.set(xlabel="False positive rate", ylabel="True positive rate", title=f"ROC {title_note}".strip())
    ax.legend(fontsize=8)
    fig.tight_layout()
    paths.append(out_dir / "roc_curve.png")
    fig.savefig(paths[-1], dpi=120)
    plt.close(fig)
    return paths


def plot_confusion(metrics: dict, name: str, out_dir: Path, title_note: str = "") -> Path:
    cm = metrics["confusion_matrix"]
    mat = np.array([[cm["tn"], cm["fp"]], [cm["fn"], cm["tp"]]])
    fig, ax = plt.subplots(figsize=(4, 3.6))
    ax.imshow(mat, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{mat[i, j]:,}", ha="center", va="center",
                    color="white" if mat[i, j] > mat.max() / 2 else "black")
    ax.set_xticks([0, 1], ["pred legit", "pred fraud"])
    ax.set_yticks([0, 1], ["true legit", "true fraud"])
    ax.set_title(f"{name} {title_note}".strip(), fontsize=9)
    fig.tight_layout()
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"confusion_{name.lower().replace(' ', '_')}.png"
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path
