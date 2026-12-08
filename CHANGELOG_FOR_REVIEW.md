# Changelog for review - Phase-I bundle (8 Dec 2026)

Baseline compared against: GitHub `shreyasbhosale123/RakshaPay`, branch `setup/project-skeleton`, commit
`1e710e0` ("Initialize RakshaPay project skeleton"). That branch contains only `README.md` (2 lines) and
`.gitignore`. Nothing was changed on GitHub; the repository was only read.

## Modified files (2)

### `README.md` - replaced
* **Before:** `# RakshaPay` / `final year project repository`.
* **After:** project description, honest scope statement, module status table, quick start, layout, documentation map.
* **Reason:** the brief requires a README with introduction, setup and execution.

### `.gitignore` - extended, nothing removed
* **Before:** venvs, `__pycache__`, `.env`, `data/raw/*`, `data/processed/*` (except READMEs), model files, OS files.
* **Added:** `.pytest_cache/` and `experiments/results/FIXTURE_*/`.
* **Reason:** the pytest cache is local junk; fixture outputs must never be committed or mistaken for results.

## Added - code

* `src/config.py`, `configs/default.json`: one settings object, pathlib paths, JSON config.
* `src/preprocessing/`: `schema.py`, `loader.py`, `cleaning.py`, `features.py`, `split.py`, `report.py`,
  `fixture.py` (Module 1).
* `src/fraud_detection/`: `baselines.py`, `metrics.py` (Module 2).
* `src/graph_learning/`: `graph_builder.py` (Module 3), `gnn.py` (GNN feasibility).
* `src/federated_learning/`: `partition.py`, `fedavg.py` (Module 4).
* `experiments/run_phase1.py`: CLI runner for all stages.
* `__init__.py` files for `src`, its subpackages and `experiments`.

## Added - tests

* `tests/conftest.py`, `test_preprocessing.py`, `test_baselines.py`, `test_graph.py`, `test_federated.py`,
  `test_pipeline_smoke.py`, `pytest.ini`. 39 tests, all passing (Linux, Python 3.13).

## Added - project files

* `requirements.txt`: 8 packages with Python 3.13-compatible minimum versions.
* `data/raw/README.md` (download instructions), `data/processed/README.md`, `experiments/results/README.md`.
* `MANIFEST.md`, `CHANGELOG_FOR_REVIEW.md`, `COPY_INTO_REPO_GUIDE.md`.

## Added - documentation

* All 14 required documents. Paths are listed in `MANIFEST.md`.
* Extra: `docs/research/paysim_dataset_analysis.md` (data dictionary, replacing an ER diagram; leakage review),
  `docs/reports/team_responsibilities.md`, `docs/diagrams/README.md`.

## Deliberately NOT included

* No dataset files, no processed data, no model weights, no result folders (fixture results are regenerated
  locally in about 1 minute).
* No React, Spring Boot, database, blockchain, LLMs, Flower or PyTorch Geometric. The reasons are given in the
  architecture document.

## Points the reviewer should check

1. `src/preprocessing/features.py`: do you agree with the strict feature choices?
2. `src/federated_learning/fedavg.py`: the client/server boundary and the privacy note.
3. `docs/reports/phase1_progress.md`: the completion estimate and its weighting.
4. `docs/research/literature_review.md`: UNVERIFIED fields must be completed before citing.
