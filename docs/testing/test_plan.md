# Test Plan and Recorded Outcomes

**How to run:** `python -m pytest -v` from the repository root.
**Test data:** every automated test uses the **synthetic fixture** or a hand-made toy example. No test uses real
PaySim. Tests check that the code is correct, **not** how well the models detect fraud.

## 1. Recorded runs

| Date | Environment | Result |
|---|---|---|
| 2026-12-08 | Linux, Python 3.13.18, pandas 3.0.5, numpy 2.5.3, scikit-learn 1.9.1, torch 2.15.0 (CPU), pytest 9.1.1 | **39 passed, 0 failed** (13.5 s) |
| 2026-12-07 | Linux, Python 3.13.18, pandas 2.2.3, numpy 2.1.3, scikit-learn 1.6.1 | **39 passed, 0 failed**, 2 warnings (sklearn/SciPy `iprint` OptimizeWarning, harmless) |
| _to fill_ | Windows, Python 3.13.14 (team laptop) | _run `python -m pytest` and record here_ |

## 2. Test cases

| ID | Test (file::function) | Purpose | Expected outcome | Recorded |
|---|---|---|---|---|
| **Module 1** | | | | |
| T1.1 | test_preprocessing::test_fixture_has_paysim_schema | Fixture matches the exact PaySim header | No schema warnings | Pass |
| T1.2 | ::test_fixture_is_reproducible | Same seed gives the same data | Identical frames | Pass |
| T1.3 | ::test_fixture_fraud_only_in_transfer_and_cash_out | Fixture follows the PaySim fraud-type pattern | Only TRANSFER/CASH_OUT | Pass |
| T1.4 | ::test_schema_rejects_missing_column | Missing column detected | SchemaError | Pass |
| T1.5 | ::test_schema_rejects_non_binary_label | Bad label detected | SchemaError | Pass |
| T1.6 | ::test_cleaning_removes_dirty_rows | 5 duplicates, 2 missing, 1 negative planted | Exactly those removed; 1000 rows remain | Pass |
| T1.7 | ::test_cleaning_restrict_types | Type filter | Only TRANSFER/CASH_OUT remain | Pass |
| T1.8 | ::test_features_exclude_target_and_rule_flag | No label leakage | isFraud and isFlaggedFraud absent; all values finite | Pass |
| T1.9 | ::test_strict_features_exclude_post_transaction_balances | Strict set has no post-transaction or receiver fields or raw ids | Absent | Pass |
| T1.10 | ::test_unknown_feature_set_raises | Input validation | ValueError | Pass |
| T1.11 | ::test_stratified_split_is_disjoint_reproducible_and_stratified | Split correctness | Disjoint, complete, reproducible; fraud-rate difference < 0.5 pp; 0 shared rows | Pass |
| T1.12 | ::test_temporal_split_trains_on_past | Temporal order | max(train step) <= min(test step) | Pass |
| T1.13 | ::test_loader_samples_csv_reproducibly | Chunked sampling from CSV | Same seed gives the same sample; size about as requested; None loads all | Pass |
| T1.14 | ::test_loader_missing_file_gives_clear_error | Missing dataset | FileNotFoundError | Pass |
| T1.15 | ::test_loader_rejects_non_paysim_csv | Wrong file | ValueError | Pass |
| T1.16 | ::test_report_written | Summary report | JSON + MD written; MD carries the fixture banner | Pass |
| **Module 2** | | | | |
| T2.1 | test_baselines::test_metrics_on_known_example | Metric arithmetic | TN2 FP1 FN1 TP1; P=R=F1=0.5 | Pass |
| T2.2 | ::test_metrics_single_class_has_no_auc | Undefined AUC handled | AUC = None | Pass |
| T2.3 | ::test_baselines_train_and_beat_random | Both models train; plots saved | PR-AUC > prevalence; PNGs exist | Pass |
| T2.4 | ::test_baselines_reject_single_class | Bad training data | ValueError | Pass |
| **Module 3** | | | | |
| T3.1 | test_graph::test_graph_nodes_edges_and_attributes | Construction on a 4-node example | 4 nodes, 4 edges (multi-edge kept), merchant tagged, labels kept | Pass |
| T3.2 | ::test_graph_statistics | Statistics | 1 fraud edge, 2 fraud nodes, max in-degree 3, 1 component | Pass |
| T3.3 | ::test_graph_sample_limit | Memory guard | Exactly 500 edges; 0 rejected | Pass |
| T3.4 | ::test_graph_export_and_plot | Export | CSV / GraphML / PNG written | Pass |
| **Module 4** | | | | |
| T4.1-2 | test_federated::test_partitions_cover_every_row_exactly_once (iid, dirichlet) | No row lost or duplicated | Union = all rows | Pass |
| T4.3 | ::test_partitions_reproducible | Seeded | Identical partitions | Pass |
| T4.4 | ::test_dirichlet_small_alpha_is_more_skewed_than_iid | Non-IID really is non-IID | Fraud-rate spread(alpha=0.1) > spread(IID) | Pass |
| T4.5 | ::test_invalid_partition_arguments | Validation | ValueError | Pass |
| T4.6 | ::test_fedavg_weighted_average_by_hand | Weighted FedAvg maths | [0,0] weight 3 + [4,8] weight 1 gives [1,2] | Pass |
| T4.7 | ::test_fedavg_identical_models_unchanged | Averaging identical models | Unchanged | Pass |
| T4.8 | ::test_fedavg_rejects_mismatched_architectures | Safety | ValueError | Pass |
| T4.9 | ::test_client_does_not_change_global_state_in_place | Client isolation | Global copy untouched; local weights changed | Pass |
| T4.10 | ::test_simulation_learns_a_separable_signal | End-to-end FL on a toy signal | 3 rounds recorded; ROC-AUC > 0.9 | Pass |
| **GNN** | | | | |
| TG.1 | test_graph::test_mean_aggregate | Neighbour averaging maths | Node 2 = mean(1, 3) = 2; others 0 | Pass |
| TG.2 | ::test_gnn_tensors_use_train_edges_only | No test edges in message passing | Edge counts and node in-degree match the training split only | Pass |
| TG.3 | ::test_gnn_feasibility_runs | Runs end to end | 2 models, valid metrics | Pass |
| **Integration** | | | | |
| TI.1 | test_pipeline_smoke::test_pipeline_all_stages_on_fixture | Whole runner | Exit 0; all 11 output files; is_fixture = true | Pass |
| TI.2 | ::test_pipeline_missing_dataset_returns_error_code | Missing data | Exit code 2 | Pass |

## 3. Manual checks to perform on real PaySim (not yet done)

| ID | Check | Expected (from public sources) |
|---|---|---|
| M1 | `--sample-size 0` report: `fraud_outside_TRANSFER_CASH_OUT` | 0 |
| M2 | `fraud_to_merchant_rows` | 0 |
| M3 | `fraud_rows` on the full file | 8,213 (as publicly reported) |
| M4 | `isFlaggedFraud_true_positives` | 16 (as publicly reported) |
| M5 | `senders_with_one_transaction_pct` | Very high; record the actual value |
| M6 | Strict vs full_balances PR-AUC gap | Record; expect full_balances higher |
| M7 | Runtime / RAM for the default 200k run on a team laptop | Record |

## 4. Not covered by tests

* Model quality on real data (that is an experiment, not a test).
* Windows execution (pending the team's run).
* Performance at full scale (6.3M rows) for graph and GNN stages. These are capped by design.
