# PaySim Dataset Analysis, Leakage Review and Data Dictionary

## 1. Availability in this Phase-I work

| Item | Status |
|---|---|
| Real PaySim file downloaded and processed | **No.** The build environment could not reach Kaggle. Every number in `experiments/results/FIXTURE_*` comes from a synthetic fixture. |
| Loader / validation tested | Yes, on a CSV written from the synthetic fixture with the exact PaySim header. |
| What you must do | Download PaySim (see `data/raw/README.md`) and run `python -m experiments.run_phase1 data --sample-size 0` once. The generated `dataset_summary.md` becomes the verified dataset statistics for the report. |

## 2. Source

* **Paper:** E. A. Lopez-Rojas, A. Elmir, S. Axelsson, "PaySim: A financial mobile money simulator for fraud
  detection", 28th European Modeling and Simulation Symposium (EMSS 2016), pp. 249-255. No DOI was found.
* **Data file:** Kaggle dataset `ealaxi/paysim1`, file `PS_20174392719_1491204439457_log.csv` (about 470 MB).
* **Nature:** synthetic transactions produced by an agent-based simulator. Public descriptions say it was
  calibrated on aggregated logs of a real mobile-money service and scaled down to 1/4 of the original size.
  We have not verified the calibration details from the paper itself.

## 3. Facts from public sources (verify with your own summary report)

Sources: the Kaggle description mirrored on GitHub (BBQtime/Synthetic-Financial-Datasets-For-Fraud-Detection),
a published PaySim analysis (contra.com, Plensia Lukosi) and Packt, *Machine Learning for Finance*, ch. 2.

| Fact | Public value | Our code checks it with |
|---|---|---|
| Rows | about 6.3 million | `raw_rows` with `--sample-size 0` |
| Time | `step` = 1 hour; 744 steps = 30 days | `step_range` |
| Fraud rows | 8,213 (reported) | `fraud_rows` |
| Fraud types | only TRANSFER and CASH_OUT | `fraud_outside_TRANSFER_CASH_OUT` (expect 0) |
| Fraud to merchants | none reported | `fraud_to_merchant_rows` (expect 0) |
| `isFlaggedFraud` | PaySim rule: transfers above 200,000 are flagged; reported to catch only 16 fraud cases | `isFlaggedFraud_rows`, `isFlaggedFraud_recall` |
| Merchant balances | `oldbalanceDest`/`newbalanceDest` have no information for `M...` receivers | documented exclusion |

Missing values and duplicates are **not** reported by these sources. Our report counts them per column.

## 4. Data dictionary (replaces an ER diagram)

**Why there is no ER diagram:** the Phase-I prototype stores no data in a database. It reads one CSV file,
processes it in memory and writes result files (JSON, PNG, CSV). There are no entities with relationships to
persist, users to manage or transactions to update, so a database would add setup work without a technical
benefit. If a later phase adds a dashboard or persistent experiment tracking, an ER diagram will be produced then.

### 4.1 Raw PaySim columns

| Column | Type | Meaning | Used as feature? |
|---|---|---|---|
| step | int | Simulated hour (1-744) | Only as hour-of-day (sin/cos) |
| type | text | CASH_IN, CASH_OUT, DEBIT, PAYMENT, TRANSFER | Yes (one-hot) |
| amount | float | Transaction amount | Yes (log) |
| nameOrig | text | Sender id (C...) | No (identifier); used as a graph node |
| oldbalanceOrg | float | Sender balance before | Yes (strict) |
| newbalanceOrig | float | Sender balance after | Ablation only |
| nameDest | text | Receiver id (C... customer, M... merchant) | Only the M/C prefix; used as a graph node |
| oldbalanceDest | float | Receiver balance before | Ablation only |
| newbalanceDest | float | Receiver balance after | Ablation only |
| isFraud | 0/1 | **Target label** | **Never** |
| isFlaggedFraud | 0/1 | Output of PaySim's built-in rule | **Never** |

### 4.2 Engineered features

`src/preprocessing/features.py` lists the reason for every feature (`FEATURE_JUSTIFICATION`) and every exclusion
(`EXCLUDED_COLUMNS`). Each run writes them into `features_and_split.json`.

## 5. Target-leakage review of balance fields

**Leakage** means a feature that would not really be available at prediction time, or that encodes the label
indirectly. The model then looks excellent in testing and fails in practice.

| Field | Risk | Decision |
|---|---|---|
| isFlaggedFraud | Produced by a fraud rule. In PaySim every flagged row is fraud. | Excluded always |
| newbalanceOrig | Post-transaction value. PaySim's bookkeeping for fraud rows can differ from legitimate rows (balance "errors"), which models exploit as a simulator artefact | Excluded in `strict` |
| oldbalanceDest / newbalanceDest | Held by the receiving institution, so not visible to the sender's bank in a federated setting. Zero/meaningless for merchants. | Excluded in `strict` |
| oldbalanceOrg | Pre-transaction balance, known to the sender's own bank | Allowed |
| amount / oldbalanceOrg | Pre-transaction values only. Strong in PaySim because simulated fraudsters empty accounts. A real signal **of the simulator**, so it must be named as such in the report. | Allowed, flagged |

The `full_balances` feature set exists only so we can **measure** how much the excluded fields inflate
results (an ablation study). Headline numbers must use `strict`.

## 6. Graph suitability

* **Natural graph:** accounts = nodes, transactions = directed edges, `isFraud` = edge label. This supports
  **edge (transaction) classification**.
* **Not supported:** fraud-ring or community detection. PaySim has no ring, group or account-level fraud labels.
  Cross-institution fraud rings must not be claimed.
* **Expected weakness:** public analyses describe most `nameOrig` values as appearing only once, so senders have
  degree 1 and the graph is star-shaped around receivers. Message passing then has little to work with. Our
  `dataset_summary` (`senders_with_one_transaction_pct`) and `graph_stats` (`nodes_with_total_degree_1_pct`,
  number of weakly connected components) measure this directly. **Check these numbers on real PaySim before
  committing to a GNN-centred contribution.** Possible fallback: AMLworld (Altman et al., NeurIPS 2023), which
  has richer graph structure and laundering-pattern labels.

## 7. Limitations

1. Synthetic data: results may not transfer to real banking data.
2. One currency, a 30-day window and simulated customer behaviour.
3. No institution field. Any "bank" partition is our assumption.
4. Fraud follows one pattern (take over account, TRANSFER, CASH_OUT), so it may be easier than real fraud.
5. Extreme imbalance (~0.13% fraud), so PR-AUC is the headline metric, not accuracy.
