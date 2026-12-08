# Team Responsibilities (4 members)

Replace "Member A-D" with names. Each member **owns** some areas and **backs up** another, so that everyone can
answer viva questions outside their own module. Everyone must be able to explain the architecture diagram and the
FedAvg loop.

| Area | Owner | Backup | Phase-I tasks still open |
|---|---|---|---|
| Literature review & research gap | Member A | Member D | Read Tang & Liang 2024 and Bashir et al. 2026; IEEE Xplore/ACM search; fill UNVERIFIED fields |
| Dataset & preprocessing (Module 1) | Member B | Member C | Download PaySim; run the full-data report; record verified dataset facts; check the leakage ablation |
| ML baselines & graph learning (Modules 2, 3, GNN) | Member C | Member A | Real-data baselines; graph stats on real data; GNN feasibility decision |
| Federated learning (Module 4) | Member D | Member B | IID vs Dirichlet (alpha 0.5, 5) runs; plan FedProx; privacy-risk reading (DLG, Melis, Nasr) |
| Testing & documentation | Member B | Member D | Run the tests on Windows; update the test plan; keep the progress report current |
| Integration & review preparation | Member A | everyone | Slides, demo rehearsal, viva mock questions |

## Weekly routine (suggested)

* **Monday:** 30-minute sync. Each owner explains their module to the others (this is viva practice).
* **Work on branches** (`feature/<area>`); merge through pull requests reviewed by the backup member.
* **Friday:** run `python -m pytest`; update `phase1_progress.md` with real results only.

## Shared knowledge checklist (every member)

- [ ] Explain why accuracy is misleading for fraud and what PR-AUC means
- [ ] Explain the strict feature set and why `isFlaggedFraud` and post-transaction balances are excluded
- [ ] Draw the FedAvg loop and compute a weighted average by hand
- [ ] Explain IID vs Dirichlet non-IID partitions
- [ ] State clearly why the prototype gives no privacy guarantee
- [ ] Explain accounts-as-nodes / transactions-as-edges and why PaySim supports edge classification but not fraud rings
