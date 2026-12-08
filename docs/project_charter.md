# Project Charter - RakshaPay

**Title:** RakshaPay - Privacy-Preserving Federated Graph Learning for Financial Fraud Detection
**Programme:** BE Information Technology (SPPU, 2019 course), final-year project
**Team:** 4 members (see `docs/reports/team_responsibilities.md`)
**Document status:** Phase-I, 8 Dec 2026

## 1. Problem statement

Fraud patterns often span several financial institutions, but each institution sees only its own transactions.
Pooling raw transaction data in one place is restricted by privacy regulation, confidentiality and competition.
Federated learning (FL) lets institutions train a shared model by exchanging model parameters instead of raw data.
Transaction data is also naturally a graph (accounts linked by payments), and graph neural networks (GNNs) can
learn from those links.

The project investigates, **in simulation**, how federated training and graph-based learning behave for
transaction-level fraud detection when institutions have very different (non-IID) data.

## 2. Motivation

* Fraud is rare (~0.1% of transactions in PaySim), so each institution has few positive examples. Collaboration
  could help.
* Raw-data sharing is often not acceptable. FL reduces raw-data movement, though it does **not** by itself make
  training private.
* Published work already combines FL and GNNs for fraud (see the literature review). Our value lies in a careful,
  reproducible, leakage-controlled evaluation, not in claiming a new combination.

## 3. Objectives

| # | Objective | Phase |
|---|---|---|
| O1 | Build a reproducible PaySim data pipeline with leakage-controlled features | I |
| O2 | Establish conventional baselines (Logistic Regression, Random Forest) with imbalance-aware metrics | I |
| O3 | Build and characterise the transaction graph | I |
| O4 | Simulate federated training across 3 institutions with non-IID partitions and weighted FedAvg | I |
| O5 | Assess whether a GNN adds signal over transaction features (feasibility) | I (prototype) / II |
| O6 | Implement a federated GNN and compare local / federated / centralised | II |
| O7 | Evaluate privacy risks and at least one mitigation (e.g. DP or secure aggregation) | II |
| O8 | Finalise the research contribution after the complete literature review | II |

## 4. Scope

**In scope:** Python research prototype; PaySim (and possibly AMLworld later); simulated clients in a single
process; scikit-learn, PyTorch, NetworkX; offline experiments; documentation and evaluation.

**Out of scope (Phase I):** real bank data or integrations; production deployment; web dashboards (React, Spring
Boot); databases; blockchain; LLMs; formal privacy guarantees; real network communication between clients.

## 5. Stakeholders

| Stakeholder | Interest |
|---|---|
| Project team (4 students) | Build, understand and defend the work |
| Internal guide / project coordinator | Technical correctness, progress against plan |
| SPPU review panel / examiners | Clear problem, honest results, viva readiness |
| (Hypothetical) financial institutions | Motivating use case only; no real institution is involved |

## 6. Assumptions and constraints

* Ordinary laptops (Windows, CPU only, about 8 GB RAM). Hence configurable sampling.
* Python 3.13. All libraries chosen have 3.13 wheels.
* PaySim is synthetic and has no institution field, so client partitions are simulated.

## 7. Success criteria for Phase I

* Every module runs from one command and has unit tests that pass.
* Baselines are reported on real PaySim with PR-AUC, recall, precision, F1 and a confusion matrix.
* The FedAvg simulation runs for a recorded number of rounds and reports global and client metrics.
* Documentation states clearly what is done, partial and pending.
