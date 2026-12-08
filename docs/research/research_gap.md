# Research Gap - PROVISIONAL (Phase-I)

> **Status: not final.** These are candidate gaps based on a first literature search (7 Dec 2026).
> The search did not cover IEEE Xplore directly, and the two closest peer-reviewed papers
> (Tang & Liang 2024; Bashir et al. 2026) have not yet been read in full. Nothing here may be presented
> as "the novel contribution" until those steps are done.

## 1. What is already established (do NOT claim as new)

| Claim we must NOT make | Why | Evidence (see literature_review.md) |
|---|---|---|
| "First to combine FL and GNN for fraud" | Several papers do this | Suzumura et al. 2019 (preprint); Tang & Liang 2024 (ESWA); FinGraphFL 2025 (MDPI); Bashir et al. 2026 (DMKD); 2SFGL 2023 (preprint); Losavio et al. 2026 (preprint) |
| "First to handle missing cross-bank edges" | Studied directly | FedSage+ 2021 (NeurIPS); FedGraph-VASP 2026 (preprint); Losavio et al. 2026 (preprint); Tian et al. 2025 (WWW, non-FL) |
| "FL preserves privacy" | Updates leak information | Zhu et al. 2019; Melis et al. 2019; Nasr et al. 2019 |
| "Non-IID harms FedAvg" as a finding | Known result | Zhao et al. 2018; Hsu et al. 2019; Li et al. 2020 (FedProx); Kairouz et al. 2021 |

## 2. Candidate gaps (provisional, each needs confirmation)

### G1 - Controlled evaluation on PaySim with simulated institutions
In our search we did **not** find a peer-reviewed paper that splits **PaySim** into simulated institutions and
compares local-only, FedAvg and centralised training with the same model. Recent FGL fraud/AML work uses AMLworld,
AMLSim, Elliptic, Ethereum or card datasets.
* **Strength of evidence:** weak-moderate. This is a dataset-level gap, not a method gap.
* **Risk:** PaySim's graph is very sparse. Most senders appear once (verified on the fixture; must be measured on
  real PaySim with our `dataset_summary` report). A GNN may therefore add little over transaction features. If so,
  that negative result is itself reportable, but it weakens a "graph learning helps" story.
* **To confirm:** search IEEE Xplore, ACM DL, ScienceDirect and Google Scholar for "PaySim" + "federated" and
  "PaySim" + "graph neural network".

### G2 - Class imbalance and non-IID together
Fraud GNNs that handle imbalance (PC-GNN, CARE-GNN) were not found evaluated under federated Dirichlet(alpha)
label-skew partitions, where one institution may hold almost no fraud.
* **Strength of evidence:** weak (our search was not exhaustive).
* **Prototype relevance:** our FedAvg simulation already produces exactly this situation (fixture run: one client
  received 4 fraud rows out of 1,546). Measuring it on real PaySim is a Phase-II experiment.

### G3 - Leakage-aware feature protocol for PaySim
Many published PaySim experiments (outside the papers listed here) use post-transaction balance fields. Our
`strict` vs `full_balances` ablation can show how much those fields inflate scores.
* **Strength of evidence:** not yet supported by a citation. We have **not** surveyed PaySim papers
  systematically, so this must not be stated as a gap until we have. It is listed as a methodological
  contribution we can make regardless.

### G4 - Privacy attack measurement on a federated fraud GNN
We did not find work measuring gradient-leakage or membership-inference attacks specifically against a federated
fraud GNN. FedGraph-VASP reports an embedding-inversion audit and Losavio et al. study DP noise, so this is
**partly covered** already. It is a possible later-phase direction, not a Phase-I claim.

## 3. Working research question (provisional wording)

> On a synthetic mobile-money dataset (PaySim) partitioned into simulated institutions with controlled non-IID
> label skew, how do local-only, federated (FedAvg) and centralised training compare for transaction-level fraud
> detection, and does adding transaction-graph information improve detection under a leakage-controlled feature set?

This question is deliberately modest. It will be revised after the reading tasks below.

## 4. Open tasks before the contribution can be fixed

1. Read Tang & Liang 2024 and Bashir et al. 2026 in full (college library / author request).
2. Search IEEE Xplore and ACM DL for federated GNN fraud papers from 2021-2026.
3. Systematically collect how PaySim papers choose features (to support or drop G3).
4. Run the Phase-I pipeline on real PaySim and check whether the graph has enough structure for G1 to be meaningful.
