# Windows Setup and Execution Guide

Target machine: Windows 10/11, VS Code, Python 3.13.14, Git, CPU only.

## 0. What was actually tested

| Environment | Result |
|---|---|
| Linux, Python 3.13.18, numpy 2.5.3, pandas 3.0.5, scikit-learn 1.9.1, networkx 3.7, matplotlib 3.11.2, seaborn 0.13.2, torch 2.15.0, pytest 9.1.1 | 39/39 tests passed; full fixture pipeline ran |
| Linux, Python 3.13.18 with **older** pandas 2.2.3, numpy 2.1.3, scikit-learn 1.6.1 | 39/39 tests passed (2 harmless warnings, see section 7) |
| **Windows** | **Not tested by us.** No Windows-specific code is used (pathlib only, no shell calls). Please run the tests and record the result in `docs/testing/test_plan.md`. |

## 1. Open the project

```powershell
cd C:\Users\LENOVO\OneDrive\Documents\Rakshyapay\RakshaPay
git checkout setup/project-skeleton      # or create a new branch, see COPY_INTO_REPO_GUIDE.md
code .
```

> **OneDrive warning:** your repository is inside OneDrive. OneDrive syncs the virtual environment
> (thousands of files) and can lock files during `pip install`. If installs fail with "Access is denied", pause
> OneDrive syncing, or move the project to a folder such as `C:\dev\RakshaPay`.

## 2. Create and activate a virtual environment

```powershell
py -3.13 --version                 # should print Python 3.13.x
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```
If PowerShell says "running scripts is disabled", run this once and then activate again:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
In VS Code: `Ctrl+Shift+P`, then "Python: Select Interpreter", then choose `.venv`.

## 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```
* On Windows, `pip install torch` downloads the **CPU** build (about 200-300 MB). You do not need CUDA.
* Check the install:
```powershell
python -c "import torch, sklearn, pandas, networkx; print(torch.__version__, sklearn.__version__, pandas.__version__)"
```

## 4. Run the tests

```powershell
python -m pytest            # expected: 39 passed
python -m pytest -v         # one line per test
```

## 5. Run the pipeline on the synthetic fixture (no download needed)

```powershell
python -m experiments.run_phase1 all --fixture
```
* Output goes to `experiments\results\FIXTURE_20000_strict_stratified_seed42\`.
* It takes about 1 minute on our test VM.
* These numbers are **not results**; they only prove the pipeline works.

## 6. Run on real PaySim

1. Download PaySim. See `data\raw\README.md`.
2. Put `PS_20174392719_1491204439457_log.csv` in `data\raw\`.
3. Run:

```powershell
# Dataset facts for the report (reads all ~6.3M rows; may take a few minutes)
python -m experiments.run_phase1 data --sample-size 0 --run-name paysim_full_data_only

# Main Phase-I experiment (200k-row sample)
python -m experiments.run_phase1 all --sample-size 200000

# Leakage ablation: post-transaction balances included (for comparison only)
python -m experiments.run_phase1 baselines --sample-size 200000 --feature-set full_balances

# Federated: IID vs non-IID
python -m experiments.run_phase1 federated --sample-size 200000 --partition iid
python -m experiments.run_phase1 federated --sample-size 200000 --partition dirichlet --alpha 0.5
python -m experiments.run_phase1 federated --sample-size 200000 --partition dirichlet --alpha 5

# Temporal split (train on earlier hours, test on later)
python -m experiments.run_phase1 baselines --sample-size 200000 --split temporal
```

**Run-name rule:** by default the run folder name includes the data source, size, feature set, split and seed.
It does **not** include the partition strategy or alpha. Use `--run-name` (e.g. `--run-name fed_iid`) whenever
you compare FL settings, otherwise later runs overwrite earlier files.

**Memory guidance.** On a PaySim-shaped 1,000,000-row CSV with a 200,000-row sample, the full `all` run took
51 s and peaked at about 1.6 GB RAM (2-core Linux VM). On an 8 GB laptop, keep `--sample-size` at or below
500,000 at first. If you run out of memory, lower `--sample-size` or `--graph-max-edges`.

## 7. Known issues and compatibility notes

| Issue | Status / fix |
|---|---|
| Python 3.13 wheels | All listed packages publish Python 3.13 wheels for Windows (numpy >= 2.1, pandas >= 2.2.3, scikit-learn >= 1.6, torch >= 2.6). Older versions would try to compile from source and fail. That is why `requirements.txt` sets these minimums. |
| PyTorch Geometric | **Not used.** Its optional compiled extensions (torch-scatter, torch-sparse) often lag behind new Python/PyTorch versions on Windows. Our GNN uses plain PyTorch instead. |
| Flower | **Not installed.** Not needed for a single-process simulation. Re-evaluate in Phase II. |
| `OptimizeWarning: Unknown solver options: iprint` | Seen only with old scikit-learn 1.6.1 + a newer SciPy. Harmless. Upgrade scikit-learn to remove it. |
| `pandas` 3.x vs 2.x | Both tested; the code works with either. |
| Long paths under OneDrive | If you see path-length errors, enable Windows long paths or move the repo closer to `C:\`. |
| PaySim missing | The runner prints download instructions and exits with code 2 instead of crashing. |
