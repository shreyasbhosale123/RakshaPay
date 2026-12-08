# Software Requirements Specification - RakshaPay Phase-I Prototype

Version 0.1, 8 Dec 2026. Structure loosely follows IEEE 830 (simplified for a research prototype).

## 1. Introduction

**Purpose.** This document specifies what the Phase-I research prototype must do.
**Product scope.** A command-line Python toolkit that loads PaySim, builds features and a transaction graph,
trains baseline and federated models, and saves metrics and plots.
**Users.** The project team and reviewers, running experiments on their own laptops.
**Definitions.** FL = federated learning; FedAvg = federated averaging; GNN = graph neural network;
PR-AUC = area under the precision-recall curve (average precision); non-IID = clients have different data
distributions; fixture = small synthetic test dataset.

## 2. Overall description

* **Environment:** Windows 10/11 (also Linux), Python 3.13, CPU only.
* **Interfaces:** command line (`python -m experiments.run_phase1 <stage>`); input CSV; output JSON/MD/PNG/CSV/GraphML.
* **Constraints:** no raw or processed datasets, model weights or credentials in Git; relative paths via pathlib.

## 3. Functional requirements

| ID | Requirement | Module | Status |
|---|---|---|---|
| FR-1 | Load the PaySim CSV from `data/raw` or a given path | 1 | Done |
| FR-2 | Sample a configurable number of rows reproducibly (seeded) | 1 | Done |
| FR-3 | Validate the schema (columns, numeric types, binary label, valid types) and report errors clearly | 1 | Done |
| FR-4 | Clean: normalise type text, drop duplicates, drop missing values, drop negative amounts/unknown types; log the counts | 1 | Done |
| FR-5 | Build features without the target or `isFlaggedFraud`; document a reason for every feature | 1 | Done |
| FR-6 | Split train/test reproducibly (stratified; temporal option) and report overlap | 1 | Done |
| FR-7 | Write a dataset summary (JSON + Markdown) | 1 | Done |
| FR-8 | Provide a clearly labelled synthetic fixture when PaySim is unavailable | 1 | Done |
| FR-9 | Train Logistic Regression and Random Forest with class weighting | 2 | Done |
| FR-10 | Report precision, recall, F1, PR-AUC, ROC-AUC, confusion matrix, classification report; save plots | 2 | Done |
| FR-11 | Build a directed multigraph (accounts as nodes, transactions as labelled edges) with a size limit | 3 | Done |
| FR-12 | Compute graph statistics, fraud-label distribution and a degree-distribution plot | 3 | Done |
| FR-13 | Export the graph (edge CSV, node CSV, GraphML) to `data/processed` | 3 | Done |
| FR-14 | Partition training data into N clients (IID or Dirichlet non-IID), reproducibly | 4 | Done |
| FR-15 | Train locally per client; aggregate with sample-weighted FedAvg | 4 | Done |
| FR-16 | Evaluate the global model on a held-out test set each round; record rounds and client metrics | 4 | Done |
| FR-17 | Compare FedAvg with centralised and local-only training of the same model | 4 | Done |
| FR-18 | GNN feasibility: graph tensors from training edges only, a GNN and a no-graph control | GNN | Done (prototype) |
| FR-19 | Federated GNN training | II | Pending |
| FR-20 | Privacy mitigation (DP / secure aggregation) and privacy-attack evaluation | II | Pending |

## 4. Non-functional requirements

| ID | Requirement | How it is met / checked |
|---|---|---|
| NFR-1 Reproducibility | Same config + seed gives the same sample, split, partitions and model initialisation | Seeds everywhere; tests check identical output |
| NFR-2 Laptop performance | Default run (200,000 rows) under ~5 min and ~2 GB RAM | Measured on a 1,000,000-row PaySim-shaped synthetic CSV: 51 s, 1.6 GB peak on a 2-core Linux VM. Real PaySim timing on Windows still to be recorded. |
| NFR-3 Portability | Runs on Windows and Linux | pathlib, no shell-specific code, `matplotlib` Agg backend. Tested on Linux only so far. |
| NFR-4 Correctness | Unit tests for every module | 39 pytest tests (see test plan) |
| NFR-5 Honesty | Synthetic results always labelled | `FIXTURE_` run folders, labelled plots and reports, `is_fixture` flag |
| NFR-6 Maintainability | Beginner-readable, typed, commented | Code review by team |
| NFR-7 Data protection | No datasets/weights in Git | `.gitignore` |
| NFR-8 Privacy claims | No privacy guarantee claimed | Stated in code docstrings and all reports |

## 5. Out of scope

User interface, database, authentication, deployment, real network communication, real bank data.
