# Phase-I Review Presentation Outline (SPPU, ~15 minutes, 14 slides)

Rule for every results slide: show only numbers from real-PaySim runs (`experiments/results/paysim_*`), never from
`FIXTURE_*` folders. If real runs are not ready, show the pipeline and the plan, and say so.

| # | Slide | Content | Speaker |
|---|---|---|---|
| 1 | Title | RakshaPay - Privacy-Preserving Federated Graph Learning for Financial Fraud Detection; team, guide, date | A |
| 2 | Problem | Fraud spans institutions; data cannot be pooled; fraud is rare | A |
| 3 | Objectives & scope | O1-O8 from the charter; Phase I vs Phase II; out-of-scope list | A |
| 4 | Literature (1/2) | Comparison table (condensed): GNN fraud, FL fraud, FGL fraud | A |
| 5 | Literature (2/2) & provisional gap | Closest work; "combination is not new"; candidate gaps G1-G2; open reading tasks | A |
| 6 | Dataset | PaySim schema, imbalance, fraud only in TRANSFER/CASH_OUT; limitations | B |
| 7 | Leakage control | Strict vs full_balances; excluded columns and reasons; (ablation result if available) | B |
| 8 | Architecture | `docs/diagrams/architecture.md` rendered | C |
| 9 | Baselines | LR vs RF: PR curve + confusion matrix + PR-AUC/recall/precision table (real data) | C |
| 10 | Transaction graph | Graph stats; degree plot; why edge classification; sparsity finding | C |
| 11 | Federated simulation | FedAvg sequence diagram; Dirichlet partitions table; FedAvg vs centralised vs local-only plot | D |
| 12 | GNN feasibility | GNN vs no-graph control; unseen-sender percentage; go/no-go reasoning | C |
| 13 | Progress & honest status | Completed / partial / pending table; ~33-37% estimate; risks | B |
| 14 | Phase-II plan & limitations | Federated GNN, FedProx, DP/secure aggregation, AMLworld; no privacy guarantee yet | D |

**Live demo (2 minutes, optional):** `python -m pytest` (show 39 passed), then
`python -m experiments.run_phase1 federated --sample-size 50000 --rounds 5` (shows rounds printed live).
Rehearse it on the demo laptop; keep screenshots as a backup.

**Diagrams for slides:** paste each Mermaid block from `docs/diagrams/` into https://mermaid.live and export a PNG.
