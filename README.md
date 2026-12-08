# RakshaPay - Privacy-Preserving Federated Graph Learning for Financial Fraud Detection

Final-year BE (Information Technology) project, SPPU, Pune. Team of four.

RakshaPay is a **research prototype**. It simulates several financial institutions that each hold their own
transaction data, train a model locally and share only model parameters with an aggregation server
(federated learning). It also studies whether graph learning (accounts as nodes, transactions as edges)
helps fraud detection.

> **Honest scope statement**
> * Federated learning and graph neural networks have **already been combined for fraud detection** in
>   published work (see `docs/research/literature_review.md`). RakshaPay does not claim that combination is new.
>   The final research contribution will be decided after the literature review is complete.
> * The "institutions" are **simulated partitions** of a synthetic dataset, not real banks.
> * Federated learning alone **does not guarantee privacy**. This prototype has no secure aggregation and no
>   differential privacy.

## Phase-I status (summary)

| Module | Status |
|---|---|
| 1. Dataset manager & preprocessing (PaySim) | Implemented and unit-tested. Not yet run on the real PaySim file. |
| 2. Logistic Regression & Random Forest baselines | Implemented and unit-tested. Real PaySim results pending. |
| 3. Transaction graph construction (NetworkX) | Implemented and unit-tested. |
| 4. Federated learning simulation (3 clients, weighted FedAvg, PyTorch) | Implemented and unit-tested. |
| GNN feasibility (edge classification, plain PyTorch) | Prototype implemented and tested for correctness. Usefulness on PaySim not yet established. |
| Federated GNN | **Pending** (later milestone). |

Full detail: `docs/reports/phase1_progress.md`.

## Quick start (Windows, PowerShell)

```powershell
cd C:\Users\LENOVO\OneDrive\Documents\Rakshyapay\RakshaPay
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

python -m pytest                                        # run all unit tests
python -m experiments.run_phase1 all --fixture          # pipeline check on SYNTHETIC data (not results)
python -m experiments.run_phase1 all --sample-size 200000   # real run, after placing PaySim in data/raw/
```

Step-by-step instructions, including problems you might hit: `docs/implementation/windows_setup.md`.

## Dataset

PaySim (Lopez-Rojas, Elmir & Axelsson, EMSS 2016), downloaded from Kaggle (`ealaxi/paysim1`).
The dataset is **not** stored in this repository. See `data/raw/README.md` for how to download it.
A small synthetic fixture (`src/preprocessing/fixture.py`) is used **only** for tests and pipeline checks.

## Repository layout

```
configs/default.json          all tunable settings
src/config.py                 settings dataclass + paths (pathlib)
src/preprocessing/            Module 1: schema, loader, cleaning, features, split, report, test fixture
src/fraud_detection/          Module 2: baselines + metrics/plots
src/graph_learning/           Module 3: graph builder; GNN feasibility prototype
src/federated_learning/       Module 4: partitioning + FedAvg simulation
experiments/run_phase1.py     command-line runner for every module
experiments/results/          metrics JSON + plots per run
tests/                        pytest unit tests
docs/                         charter, SRS, research, architecture, diagrams, guides, reports
```

## Documentation map

| Document | Purpose |
|---|---|
| `docs/project_charter.md` | Problem, objectives, scope, stakeholders |
| `docs/requirements/SRS.md` | Functional and non-functional requirements |
| `docs/research/literature_review.md` | Verified paper comparison table |
| `docs/research/research_gap.md` | Provisional research gaps |
| `docs/research/paysim_dataset_analysis.md` | Dataset facts, leakage analysis, data dictionary |
| `docs/architecture/system_architecture.md` | Components and data flow |
| `docs/architecture/technical_design.md` | Module-level design and algorithms |
| `docs/diagrams/` | Mermaid diagrams (architecture, DFD 0/1, use case, sequence, activity) |
| `docs/implementation/module_guide.md` | Beginner explanation of every module (10 questions each) |
| `docs/implementation/windows_setup.md` | Exact setup and run commands |
| `docs/testing/test_plan.md` | Test cases, expected and recorded outcomes |
| `docs/reports/phase1_progress.md` | Completed / partial / pending work |
| `docs/reports/viva_preparation.md` | Likely examiner questions with answers |
| `docs/reports/phase1_presentation_outline.md` | Slide outline for the SPPU review |
| `docs/reports/team_responsibilities.md` | Work split for the four members |
