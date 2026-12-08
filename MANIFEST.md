# MANIFEST - RakshaPay_Phase1_Bundle.zip

Compared with GitHub branch `setup/project-skeleton` (commit `1e710e0`), which contains only `README.md` and
`.gitignore`. **59 files**: 2 modified, 57 new. No datasets, model weights or result
folders are included.

| File | Purpose | Status |
|---|---|---|
| `.gitignore` | Git ignore rules (original lines kept; 2 added) | MODIFIED |
| `CHANGELOG_FOR_REVIEW.md` | What changed versus the GitHub branch and why | NEW |
| `COPY_INTO_REPO_GUIDE.md` | Beginner guide: copy bundle into local repo, run, commit | NEW |
| `MANIFEST.md` | This file | NEW |
| `README.md` | Project introduction, status, setup and execution | MODIFIED |
| `configs/default.json` | Default experiment settings | NEW |
| `data/processed/README.md` | Explains generated graph exports (ignored by Git) | NEW |
| `data/raw/README.md` | PaySim download instructions (dataset itself not included) | NEW |
| `docs/architecture/system_architecture.md` | Required doc 6: components and data flow | NEW |
| `docs/architecture/technical_design.md` | Required doc 7: module design and algorithms | NEW |
| `docs/diagrams/README.md` | Required doc 8: index of diagrams; why there is no ER diagram | NEW |
| `docs/diagrams/activity.md` | Mermaid: pipeline activity | NEW |
| `docs/diagrams/architecture.md` | Mermaid: system architecture | NEW |
| `docs/diagrams/dfd_level0.md` | Mermaid: DFD Level 0 | NEW |
| `docs/diagrams/dfd_level1.md` | Mermaid: DFD Level 1 | NEW |
| `docs/diagrams/sequence_fedavg.md` | Mermaid: FedAvg sequence | NEW |
| `docs/diagrams/use_case.md` | Mermaid: use case | NEW |
| `docs/implementation/module_guide.md` | Required doc 9: each module explained (10 questions) | NEW |
| `docs/implementation/windows_setup.md` | Required doc 10: Windows setup, commands, compatibility | NEW |
| `docs/project_charter.md` | Required doc 2: problem, objectives, scope, stakeholders | NEW |
| `docs/reports/phase1_presentation_outline.md` | Required doc 14: review slide outline | NEW |
| `docs/reports/phase1_progress.md` | Required doc 12: completed / partial / pending, estimate | NEW |
| `docs/reports/team_responsibilities.md` | Four-member responsibility table | NEW |
| `docs/reports/viva_preparation.md` | Required doc 13: explanations and examiner questions | NEW |
| `docs/requirements/SRS.md` | Required doc 3: functional and non-functional requirements | NEW |
| `docs/research/literature_review.md` | Required doc 4: verified comparison table and entries | NEW |
| `docs/research/paysim_dataset_analysis.md` | Dataset facts, leakage review, data dictionary (instead of ER diagram) | NEW |
| `docs/research/research_gap.md` | Required doc 5: provisional gaps with evidence | NEW |
| `docs/testing/test_plan.md` | Required doc 11: test cases and recorded outcomes | NEW |
| `experiments/__init__.py` | Makes experiments importable as a package | NEW |
| `experiments/results/README.md` | Explains result files; fixture results are not evidence | NEW |
| `experiments/run_phase1.py` | Command-line runner for all Phase-I stages | NEW |
| `pytest.ini` | pytest configuration (test folder) | NEW |
| `requirements.txt` | Python 3.13-compatible dependencies | NEW |
| `src/__init__.py` | Package marker | NEW |
| `src/config.py` | Settings dataclass and pathlib paths | NEW |
| `src/federated_learning/__init__.py` | Package marker (Module 4) | NEW |
| `src/federated_learning/fedavg.py` | Clients, weighted FedAvg, centralised/local references | NEW |
| `src/federated_learning/partition.py` | IID and Dirichlet non-IID client partitions | NEW |
| `src/fraud_detection/__init__.py` | Package marker (Module 2) | NEW |
| `src/fraud_detection/baselines.py` | Logistic Regression and Random Forest baselines | NEW |
| `src/fraud_detection/metrics.py` | Imbalance-aware metrics and plots | NEW |
| `src/graph_learning/__init__.py` | Package marker (Module 3 / GNN) | NEW |
| `src/graph_learning/gnn.py` | GNN feasibility prototype (edge classification, plain PyTorch) | NEW |
| `src/graph_learning/graph_builder.py` | Transaction multigraph, statistics, export | NEW |
| `src/preprocessing/__init__.py` | Package marker (Module 1) | NEW |
| `src/preprocessing/cleaning.py` | Cleaning with removal log | NEW |
| `src/preprocessing/features.py` | Leakage-controlled features with written reasons | NEW |
| `src/preprocessing/fixture.py` | Synthetic PaySim-shaped TEST FIXTURE (not real data) | NEW |
| `src/preprocessing/loader.py` | Chunked, seeded PaySim loader and sampler | NEW |
| `src/preprocessing/report.py` | Dataset summary report (JSON + Markdown) | NEW |
| `src/preprocessing/schema.py` | PaySim schema and validation | NEW |
| `src/preprocessing/split.py` | Stratified/temporal split and overlap report | NEW |
| `tests/conftest.py` | Shared pytest fixtures (synthetic data) | NEW |
| `tests/test_baselines.py` | 4 tests for Module 2 | NEW |
| `tests/test_federated.py` | 10 tests for Module 4 | NEW |
| `tests/test_graph.py` | 7 tests for Module 3 and the GNN | NEW |
| `tests/test_pipeline_smoke.py` | 2 end-to-end runner tests | NEW |
| `tests/test_preprocessing.py` | 16 tests for Module 1 | NEW |
