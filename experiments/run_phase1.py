"""RakshaPay Phase-I experiment runner.

Run from the repository root:

    python -m experiments.run_phase1 all --fixture                 # synthetic fixture (pipeline check only)
    python -m experiments.run_phase1 all --sample-size 200000      # real PaySim from data/raw/
    python -m experiments.run_phase1 data --sample-size 50000      # only Module 1
    python -m experiments.run_phase1 baselines | graph | federated | gnn

Outputs go to experiments/results/<run_name>/ (metrics JSON, reports, PNG plots).
Runs on the fixture are written to a folder whose name starts with
"FIXTURE_" and every plot/report is labelled as synthetic.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import DATA_PROCESSED_DIR, DEFAULT_CONFIG_FILE, RESULTS_DIR, Phase1Config
from src.fraud_detection.baselines import random_forest_importances, train_and_evaluate
from src.fraud_detection.metrics import plot_confusion, plot_curves, save_json
from src.preprocessing.cleaning import clean_transactions
from src.preprocessing.features import EXCLUDED_COLUMNS, FEATURE_JUSTIFICATION, build_features
from src.preprocessing.fixture import FIXTURE_TAG, make_paysim_fixture
from src.preprocessing.loader import load_paysim
from src.preprocessing.report import summarise_dataset, write_dataset_report
from src.preprocessing.split import split_indices, split_overlap_report

STAGES = ("data", "baselines", "graph", "federated", "gnn", "all")


def parse_args(argv: list[str] | None = None) -> tuple[str, Phase1Config]:
    p = argparse.ArgumentParser(description="RakshaPay Phase-I pipeline")
    p.add_argument("stage", choices=STAGES)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG_FILE)
    p.add_argument("--data", type=str, help="path to PaySim CSV (default: auto-detect in data/raw)")
    p.add_argument("--sample-size", type=int, help="rows to sample; 0 = all rows")
    p.add_argument("--fixture", action="store_true", help="use the synthetic test fixture (NOT real data)")
    p.add_argument("--fixture-rows", type=int)
    p.add_argument("--feature-set", choices=["strict", "full_balances"])
    p.add_argument("--split", choices=["stratified", "temporal"], dest="split_strategy")
    p.add_argument("--partition", choices=["iid", "dirichlet"], dest="partition_strategy")
    p.add_argument("--alpha", type=float, dest="dirichlet_alpha")
    p.add_argument("--rounds", type=int, dest="fl_rounds")
    p.add_argument("--graph-max-edges", type=int)
    p.add_argument("--seed", type=int)
    p.add_argument("--run-name", type=str)
    a = p.parse_args(argv)

    cfg = Phase1Config.from_json(a.config) if a.config and Path(a.config).exists() else Phase1Config()
    if a.data:
        cfg.data_path = a.data
    if a.sample_size is not None:
        cfg.sample_size = None if a.sample_size == 0 else a.sample_size
    if a.fixture:
        cfg.use_fixture = True
    for name in ("fixture_rows", "feature_set", "split_strategy", "partition_strategy", "dirichlet_alpha",
                 "fl_rounds", "graph_max_edges", "seed"):
        val = getattr(a, name)
        if val is not None:
            setattr(cfg, name, val)
    cfg.extra["run_name"] = a.run_name
    return a.stage, cfg


def run_dir_for(cfg: Phase1Config) -> Path:
    name = cfg.extra.get("run_name")
    if not name:
        src = "FIXTURE" if cfg.use_fixture else "paysim"
        size = cfg.fixture_rows if cfg.use_fixture else (cfg.sample_size or "all")
        name = f"{src}_{size}_{cfg.feature_set}_{cfg.split_strategy}_seed{cfg.seed}"
    if cfg.use_fixture and not name.startswith("FIXTURE"):
        name = "FIXTURE_" + name
    d = RESULTS_DIR / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def prepare_data(cfg: Phase1Config, out: Path) -> dict:
    """Module 1: load -> validate -> clean -> report -> features -> split."""
    if cfg.use_fixture:
        raw = make_paysim_fixture(cfg.fixture_rows, seed=cfg.seed, add_dirty_rows=True)
        source = f"{FIXTURE_TAG} (generated, {cfg.fixture_rows} rows + dirty rows)"
    else:
        raw = load_paysim(cfg.data_path, cfg.sample_size, cfg.seed)
        source = f"PaySim CSV ({cfg.data_path or 'auto-detected in data/raw'}), sample_size={cfg.sample_size}"
    clean, log = clean_transactions(raw, cfg.restrict_to_fraud_types)
    summary = summarise_dataset(raw, clean, log, source)
    write_dataset_report(summary, out, cfg.use_fixture)

    X, y = build_features(clean, cfg.feature_set)
    tr, te = split_indices(clean, cfg.split_strategy, cfg.test_size, cfg.seed)
    overlap = split_overlap_report(clean, tr, te)
    save_json({"feature_set": cfg.feature_set, "features": {f: FEATURE_JUSTIFICATION.get(f, "ablation feature") for f in X.columns},
               "excluded_columns": EXCLUDED_COLUMNS, "split": cfg.split_strategy, "split_overlap": overlap},
              out / "features_and_split.json")
    print(f"[data] {summary['clean_rows']:,} clean rows, {summary['fraud_rows']:,} fraud "
          f"({summary['fraud_rate']*100:.3f}%); train {len(tr):,} / test {len(te):,}")
    return {"raw": raw, "clean": clean, "X": X, "y": y, "train_idx": tr, "test_idx": te, "summary": summary}


def stage_baselines(cfg, d, out, note):
    X, y, tr, te = d["X"], d["y"], d["train_idx"], d["test_idx"]
    metrics, scores = train_and_evaluate(X.iloc[tr], y.iloc[tr], X.iloc[te], y.iloc[te], cfg.seed)
    # Re-fit RF once more to read importances (same seed -> same model).
    from src.fraud_detection.baselines import make_models
    rf = make_models(cfg.seed)["Random Forest"].fit(X.iloc[tr], y.iloc[tr])
    metrics["Random Forest"]["feature_importances"] = random_forest_importances(rf, list(X.columns))
    save_json(metrics, out / "baseline_metrics.json")
    yt = y.iloc[te].to_numpy()
    plot_curves({k: (yt, s) for k, s in scores.items()}, out, note)
    for k, m in metrics.items():
        plot_confusion(m, k, out, note)
        print(f"[baselines] {k}: precision={m['precision']:.3f} recall={m['recall']:.3f} "
              f"f1={m['f1']:.3f} PR-AUC={m['pr_auc']:.3f} ROC-AUC={m['roc_auc']:.3f}")
    return metrics


def stage_graph(cfg, d, out, note):
    from src.graph_learning.graph_builder import build_transaction_graph, export_graph, graph_statistics, plot_degree_distribution, save_stats
    t0 = time.time()
    g = build_transaction_graph(d["clean"], cfg.graph_max_edges, cfg.seed)
    stats = graph_statistics(g)
    stats["build_seconds"] = round(time.time() - t0, 2)
    stats["max_edges_setting"] = cfg.graph_max_edges
    save_stats(stats, out / "graph_stats.json")
    plot_degree_distribution(g, out / "degree_distribution.png", note)
    export_dir = DATA_PROCESSED_DIR / out.name
    paths = export_graph(g, export_dir)
    print(f"[graph] {stats['nodes']:,} nodes, {stats['edges']:,} edges, {stats['fraud_edges']} fraud edges, "
          f"{stats['weakly_connected_components']:,} weak components; exported to {export_dir}")
    return {"stats": stats, "exports": {k: str(v) for k, v in paths.items()}}


def stage_federated(cfg, d, out, note):
    from src.federated_learning.fedavg import FederatedClient, predict_proba, run_federated_simulation, train_centralised, train_local_only
    from src.federated_learning.partition import describe_partitions, make_partitions
    from src.fraud_detection.metrics import compute_metrics
    import matplotlib.pyplot as plt

    X = d["X"].to_numpy(dtype=np.float32)
    y = d["y"].to_numpy()
    tr, te = d["train_idx"], d["test_idx"]
    X_tr, y_tr, X_te, y_te = X[tr], y[tr], X[te], y[te]
    parts = make_partitions(y_tr, cfg.partition_strategy, cfg.num_clients, cfg.dirichlet_alpha, cfg.seed)
    part_info = describe_partitions(y_tr, parts)
    clients = [FederatedClient(i, X_tr[p], y_tr[p], cfg.seed) for i, p in enumerate(parts)]
    del X_tr  # the server-side code below only uses the test set and client objects
    common = dict(batch_size=cfg.batch_size, lr=cfg.learning_rate, seed=cfg.seed)

    fl = run_federated_simulation(clients, X_te, y_te, X.shape[1], cfg.fl_rounds, cfg.local_epochs, **common)
    fl.pop("final_state")
    total_epochs = cfg.fl_rounds * cfg.local_epochs
    central = train_centralised(X[tr], y_tr, X.shape[1], total_epochs, **common)
    central_m = compute_metrics(y_te, predict_proba(central, X_te))
    local_only = []
    for c in clients:
        m = compute_metrics(y_te, predict_proba(train_local_only(c, X.shape[1], total_epochs, **common), X_te))
        local_only.append({"client": c.client_id, **{k: m[k] for k in ("precision", "recall", "f1", "pr_auc", "roc_auc")}})

    result = {"partition_strategy": cfg.partition_strategy, "dirichlet_alpha": cfg.dirichlet_alpha,
              "num_clients": cfg.num_clients, "local_epochs": cfg.local_epochs, "partitions": part_info,
              "fedavg": fl, "centralised_same_model": central_m, "local_only_models_on_global_test": local_only,
              "privacy_note": "Simulation only: no secure aggregation, no differential privacy, no formal privacy guarantee."}
    save_json(result, out / "federated_metrics.json")

    rounds = [h["round"] for h in fl["history"]]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(rounds, [h["global_test"]["pr_auc"] for h in fl["history"]], "o-", label="FedAvg global PR-AUC")
    ax.axhline(central_m["pr_auc"], ls="--", c="k", label="centralised PR-AUC")
    for lo in local_only:
        ax.axhline(lo["pr_auc"], ls=":", lw=1, label=f"client {lo['client']} alone")
    ax.set(xlabel="communication round", ylabel="PR-AUC on held-out test", title=f"FedAvg {cfg.partition_strategy} {note}".strip())
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out / "fedavg_rounds.png", dpi=120)
    plt.close(fig)
    print(f"[federated] partitions={part_info}")
    print(f"[federated] FedAvg after {cfg.fl_rounds} rounds PR-AUC={fl['final_global_test']['pr_auc']:.3f}; "
          f"centralised PR-AUC={central_m['pr_auc']:.3f}; local-only PR-AUC="
          f"{[round(lo['pr_auc'], 3) for lo in local_only]}")
    return result


def stage_gnn(cfg, d, out, note):
    from src.graph_learning.gnn import run_gnn_feasibility
    res = run_gnn_feasibility(d["clean"], d["X"], d["train_idx"], d["test_idx"], cfg.gnn_epochs, cfg.gnn_hidden, cfg.seed)
    save_json(res, out / "gnn_feasibility.json")
    for k, v in res["models"].items():
        m = v["test_metrics"]
        print(f"[gnn] {k}: PR-AUC={m['pr_auc']:.3f} ROC-AUC={m['roc_auc']:.3f} f1={m['f1']:.3f}")
    print(f"[gnn] test edges whose sender never appears in training: {res['test_edges_with_unseen_sender_pct']:.1f}%")
    return res


def main(argv: list[str] | None = None) -> int:
    stage, cfg = parse_args(argv)
    out = run_dir_for(cfg)
    note = "[SYNTHETIC FIXTURE]" if cfg.use_fixture else ""
    t0 = time.time()
    try:
        d = prepare_data(cfg, out)
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    ran = ["data"]
    for name, fn in [("baselines", stage_baselines), ("graph", stage_graph), ("federated", stage_federated), ("gnn", stage_gnn)]:
        if stage in (name, "all"):
            fn(cfg, d, out, note)
            ran.append(name)
    import sklearn, torch, networkx  # noqa: E401  (versions for the run record)
    save_json({"stages": ran, "config": cfg.to_dict(), "is_fixture": cfg.use_fixture,
               "python": sys.version.split()[0], "platform": platform.platform(),
               "versions": {"numpy": np.__version__, "pandas": pd.__version__, "sklearn": sklearn.__version__,
                            "torch": torch.__version__, "networkx": networkx.__version__},
               "seconds": round(time.time() - t0, 1)}, out / "run_info.json")
    print(f"Done in {time.time() - t0:.1f}s. Results: {out}")
    if cfg.use_fixture:
        print("NOTE: these numbers come from the SYNTHETIC FIXTURE and are not experimental results.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
