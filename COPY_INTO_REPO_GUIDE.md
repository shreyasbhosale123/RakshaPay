# How to copy this bundle into your repository and run it

Your GitHub repo (branch `setup/project-skeleton`, commit `1e710e0`) contains only `README.md` and `.gitignore`.
So every file in this bundle is **new** except those two. See `MANIFEST.md`.

## Step 1 - Make a safe branch

Open PowerShell in VS Code (`Ctrl+backtick`):

```powershell
cd C:\Users\LENOVO\OneDrive\Documents\Rakshyapay\RakshaPay
git status                                  # should say "nothing to commit"; if not, commit or stash first
git checkout setup/project-skeleton
git pull
git checkout -b phase1/implementation       # all bundle changes go on this new branch
```

## Step 2 - Back up the two files that will be replaced

```powershell
copy README.md README.old.md
copy .gitignore .gitignore.old
```
The changes are listed in `CHANGELOG_FOR_REVIEW.md`. The new `.gitignore` keeps every original line and adds two.

## Step 3 - Unzip into the repository folder

1. Right-click `RakshaPay_Phase1_Bundle.zip`, choose **Extract All...**, and extract to a temporary folder,
   e.g. `C:\Users\LENOVO\Downloads\bundle`.
2. Inside it there is one folder, `RakshaPay\`. Copy **the contents of that folder** (not the folder itself) into
   `C:\Users\LENOVO\OneDrive\Documents\Rakshyapay\RakshaPay\`. Choose **Replace** for `README.md` and `.gitignore`.

Or in PowerShell:
```powershell
Expand-Archive -Path $HOME\Downloads\RakshaPay_Phase1_Bundle.zip -DestinationPath $HOME\Downloads\bundle -Force
Copy-Item -Path $HOME\Downloads\bundle\RakshaPay\* -Destination . -Recurse -Force
Copy-Item -Path $HOME\Downloads\bundle\RakshaPay\.gitignore -Destination . -Force
```
(`*` skips hidden dot-files in some shells, so `.gitignore` is copied separately.)

Check: `src\preprocessing\loader.py`, `tests\test_federated.py` and `docs\diagrams\architecture.md` should now exist.

## Step 4 - Set up Python and run the tests

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest
```
Expected: `39 passed`. If anything fails, copy the full error into a message to your guide or to Claude.

## Step 5 - Run the demo, then the real dataset

```powershell
python -m experiments.run_phase1 all --fixture            # synthetic pipeline check
# download PaySim into data\raw\ (see data\raw\README.md), then:
python -m experiments.run_phase1 all --sample-size 200000
```
Open `experiments\results\paysim_200000_strict_stratified_seed42\` and look at `dataset_summary.md`, the PNG plots
and the JSON metrics.

## Step 6 - Review, then commit (you do this, not Claude)

```powershell
git status                       # check: no .csv under data\, no .venv, no FIXTURE_ folders
del README.old.md, .gitignore.old
git add .
git commit -m "Phase-I: data pipeline, baselines, graph, FedAvg simulation, GNN feasibility, docs"
git push -u origin phase1/implementation
```
Then open a Pull Request on GitHub from `phase1/implementation` into `setup/project-skeleton` (or `main`), so a
teammate can review it before merging.

## Step 7 - Record real results

* Add the Windows test result to `docs/testing/test_plan.md` (section 1).
* Add real dataset figures and metrics to `docs/reports/phase1_progress.md`.
* Commit the small `experiments\results\paysim_*` folders as evidence.
