# data/raw - put the PaySim CSV here (it is NOT committed to Git)

1. Sign in to Kaggle and open the dataset **"Synthetic Financial Datasets For Fraud Detection"** (Kaggle id `ealaxi/paysim1`, by E. Lopez-Rojas).
2. Download and unzip it. You get one CSV of about 470 MB:
   `PS_20174392719_1491204439457_log.csv`
3. Put that file in this folder: `data/raw/PS_20174392719_1491204439457_log.csv`.

The loader automatically finds any file here named `PS_*.csv` or containing `paysim` in its name.
Everything in this folder except this README is excluded by `.gitignore`, so the dataset is never pushed.

Optional (Kaggle CLI, needs an API token in `%USERPROFILE%\.kaggle\kaggle.json`):

```powershell
pip install kaggle
kaggle datasets download -d ealaxi/paysim1 -p data/raw --unzip
```

Cite the dataset as: E. A. Lopez-Rojas, A. Elmir, S. Axelsson, "PaySim: A financial mobile money simulator for fraud detection", Proc. 28th European Modeling and Simulation Symposium (EMSS 2016), pp. 249-255.
