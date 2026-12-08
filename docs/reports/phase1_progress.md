# Phase-I Progress Report (as of 8 Dec 2026)

## 1. Summary

The Phase-I **software** is built and unit-tested: a data pipeline, conventional baselines, a transaction graph,
a 3-client FedAvg simulation and a GNN feasibility prototype. **No experiment has yet been run on the real
PaySim file**, because the build environment could not download it. Every number produced so far comes from a
synthetic fixture and is **not** an experimental result. The single most important next step is to run the
pipeline on real PaySim on a team laptop.

## 2. Status by deliverable

### Completed (implemented and tested)

| Item | Evidence |
|---|---|
| Module 1: loader with chunked seeded sampling, schema validation, cleaning, leakage-controlled features, stratified and temporal split, dataset report | `src/preprocessing/*`; 16 tests pass |
| Module 2: Logistic Regression and Random Forest with class weighting; precision, recall, F1, PR-AUC, ROC-AUC, confusion matrix, classification report; plots | `src/fraud_detection/*`; 4 tests pass |
| Module 3: MultiDiGraph construction, statistics, degree plot, CSV/GraphML export, sample cap | `graph_builder.py`; 4 tests pass |
| Module 4: reproducible IID/Dirichlet partitions, PyTorch MLP clients, sample-weighted FedAvg, per-round global metrics, client metrics, centralised and local-only references | `src/federated_learning/*`; 10 tests pass |
| Command-line runner for all stages, with run records | `experiments/run_phase1.py`; 2 integration tests pass |
| Synthetic test fixture, clearly labelled | `src/preprocessing/fixture.py` |
| Documentation set (14 required documents + dataset analysis + team plan + diagrams) | `docs/` |

### Partially completed

| Item | What is done | What remains |
|---|---|---|
| GNN feasibility | Directed GraphSAGE-style edge classifier in plain PyTorch, train-only graph, no-graph control, tests | Run on real PaySim; tune; decide whether PaySim is graph-suitable |
| Literature review | 29 papers + dataset paper verified bibliographically; comparison table | Read the 2 closest peer-reviewed papers in full; search IEEE Xplore and ACM DL; fill UNVERIFIED fields |
| Research gap | 4 provisional candidate gaps with evidence and risks | Confirm or drop each after the reading tasks |
| Dataset verification | Schema and facts from public sources; code checks for each | Run `data --sample-size 0` on the real file and record the figures |
| Windows validation | No Windows-specific code | Team must run the tests on Windows and record them |

### Pending (not started)

* Real-PaySim baseline, FL and GNN results (the main evidence gap)
* Threshold tuning on a validation split; hyperparameter search; XGBoost
* Federated GNN (Phase II)
* FedProx or other non-IID-robust aggregation
* Privacy mitigation (DP / secure aggregation) and privacy-attack evaluation
* Second dataset (e.g. AMLworld) if PaySim's graph proves too sparse
* Final research contribution statement

## 3. What the synthetic fixture run showed (pipeline behaviour only)

These observations describe the **code's behaviour on fake data**. They are not findings about fraud detection.

* The pipeline ran end to end in about 1 minute for 20,000 rows.
* Dirichlet partition with alpha = 0.5 produced very uneven clients (243 / 1,546 / 14,211 training rows, holding
  40 / 4 / 117 fraud rows). This confirms the non-IID setting works as intended, and also that alpha = 0.5 can give a
  client very few fraud cases.
* About 98% of test transactions had a sender never seen in training. This is how we expect PaySim to behave (the
  fixture copies PaySim's "most senders appear once" pattern), and it is the main risk for the GNN direction.

## 4. Honest completion estimate

The percentage depends on how the whole project is weighted. Below is our weighting of the **entire project**
(Phase I + II) and the share of each part that is genuinely done. Your guide may weight it differently; the table
lets them check.

| Work package | Weight | Done | Contribution |
|---|---:|---:|---:|
| Literature review and research gap | 10% | 50% | 5.0 |
| Data pipeline (Module 1) | 10% | 85% (not yet run on real data) | 8.5 |
| Conventional baselines (Module 2) | 8% | 65% (code done, no real results) | 5.2 |
| Graph construction (Module 3) | 7% | 70% | 4.9 |
| FL simulation (Module 4) | 12% | 55% (no FedProx, no real results) | 6.6 |
| GNN | 12% | 20% (feasibility prototype only) | 2.4 |
| Federated GNN | 15% | 0% | 0.0 |
| Privacy evaluation / mitigation | 8% | 0% | 0.0 |
| Experiments and analysis on real data | 10% | 0% | 0.0 |
| Documentation and final report | 8% | 45% | 3.6 |
| **Total** | 100% | | **~36%** |

**Assessment:** about **33-37%** of the whole project is complete, inside the 30-40% target band. It should
**not** be presented as 40%. Running the pipeline on real PaySim and recording the results (about one working day
for the team) would close the largest evidence gap. It would justify roughly 38-40%, because the experiments row and
the "no real results" discounts above would then move.

## 5. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| PaySim graph too sparse for GNNs to help | GNN direction weak | Measure it first (dataset and graph stats); have AMLworld as a fallback dataset |
| Strong simulator artefacts (account draining) make every model look good | Inflated results | Strict feature set; ablation; temporal split; report honestly |
| Closest papers already cover our idea | Novelty problem | Read them first; frame the work as a controlled evaluation |
| FedAvg fails under extreme label skew | Poor FL results | Report it; add FedProx; try several alpha values |
| Windows or OneDrive install problems | Lost time | Setup guide section 7; move the repo out of OneDrive if needed |
