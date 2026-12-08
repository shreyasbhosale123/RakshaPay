"""End-to-end smoke test: the full Phase-I pipeline runs on a tiny synthetic fixture.

This checks that the modules connect correctly. It does NOT check model quality.
"""

import json

from experiments.run_phase1 import main
from src.config import RESULTS_DIR


def test_pipeline_all_stages_on_fixture():
    run = "FIXTURE_pytest_smoke"
    code = main(["all", "--fixture", "--fixture-rows", "3000", "--rounds", "2", "--graph-max-edges", "2000",
                 "--run-name", run])
    assert code == 0
    out = RESULTS_DIR / run
    for f in ("dataset_summary.json", "dataset_summary.md", "features_and_split.json", "baseline_metrics.json",
              "graph_stats.json", "federated_metrics.json", "gnn_feasibility.json", "run_info.json",
              "pr_curve.png", "degree_distribution.png", "fedavg_rounds.png"):
        assert (out / f).exists(), f
    info = json.loads((out / "run_info.json").read_text(encoding="utf-8"))
    assert info["is_fixture"] is True
    fed = json.loads((out / "federated_metrics.json").read_text(encoding="utf-8"))
    assert fed["fedavg"]["communication_rounds"] == 2


def test_pipeline_missing_dataset_returns_error_code(tmp_path):
    assert main(["data", "--data", str(tmp_path / "missing.csv"), "--run-name", "FIXTURE_pytest_missing"]) == 2
