# Module Guide - explained for beginners

Each module answers the same 10 questions so you can prepare for the viva module by module.
Commands assume you are in the repository root with the virtual environment active.

---

## Module 1 - Dataset Manager and Preprocessing (`src/preprocessing/`)

**1. What problem does it solve?**
Raw data is large, may be dirty, and contains columns that would let a model "cheat". This module turns the
PaySim CSV into a clean, honest training set.

**2. Why is it required?**
Every later module depends on it. If the features leak the answer, every result after this point is fake.

**3. Input.**
The PaySim CSV (6.3M rows, 11 columns), or the synthetic fixture for testing. Settings: `sample_size`, `seed`,
`feature_set`, `split_strategy`.

**4. What happens internally?**
```
CSV --(chunks of 500k rows, keep each row with prob p)--> sample
   --> validate schema (11 columns? numeric? label 0/1?)
   --> clean (normalise type text, drop duplicates, drop missing, drop negative amounts)
   --> report (fraud rate, fraud by type, duplicates, missing values, account statistics)
   --> features (12 strict features, each with a written reason)
   --> split (80/20 stratified, seed 42)
```
Example: a row with `type=TRANSFER, amount=181, oldbalanceOrg=181` becomes
`amount_log=5.20, type_TRANSFER=1, amount_to_balance=log(1+181/182)=0.69, orig_balance_zero=0, ...`.
The values `newbalanceOrig=0` and `isFraud=1` are **not** copied into the features.

**5. Output.**
`dataset_summary.md/json`, `features_and_split.json` (feature reasons, excluded columns, split overlap), and
in-memory `X`, `y`, train/test indices.

**6. Algorithms used.**
* Bernoulli random sampling.
* Rule-based cleaning.
* Log and cyclic (sin/cos) transforms.
* Stratified random split (scikit-learn `train_test_split`).

**7. Why these?**
* Bernoulli sampling keeps the class ratio on average and works chunk by chunk, so memory stays low.
* The log transform squeezes huge amounts into a usable range.
* sin/cos makes 23:00 and 00:00 neighbours.
* Stratifying keeps the rare fraud class at the same rate in train and test.

**8. How to run.**
```powershell
python -m experiments.run_phase1 data --sample-size 200000
python -m experiments.run_phase1 data --fixture        # synthetic, for checking only
```

**9. How to test.**
`python -m pytest tests/test_preprocessing.py -v` (16 tests). They check:
* schema errors are raised
* cleaning removes exactly the dirty rows planted in the fixture
* the label and rule flag never appear in the features
* splits are disjoint, reproducible and stratified
* the loader samples reproducibly

**10. Limitations.**
* The sample size is approximate (Bernoulli sampling), not exact.
* The "strict" set is our judgement about what a bank knows at request time.
* `amount_to_balance` is very strong only because PaySim's simulated fraudsters drain accounts.
* Not yet run on the real file.

---

## Module 2 - Conventional baselines (`src/fraud_detection/`)

**1. Problem.** We need a reference: how well can ordinary ML detect fraud from the same features?

**2. Why required.** Without a baseline, no one can tell whether federated or graph models help. Weber et al.
(2019) found that a Random Forest beat a GCN, so strong baselines matter.

**3. Input.** `X_train, y_train, X_test, y_test` from Module 1.

**4. Internally.**
* **Logistic Regression:** standardise the features (fit on train only), then learn one weight per feature;
  `probability = sigmoid(w.x + b)`.
* **Random Forest:** 200 decision trees, each trained on a bootstrap sample. The prediction is the average vote.
* Both use class weights so a missed fraud costs more than a false alarm.
* Metrics are computed at threshold 0.5. The PR and ROC curves cover all thresholds.

**5. Output.** `baseline_metrics.json` (precision, recall, F1, PR-AUC, ROC-AUC, accuracy, confusion matrix,
classification report, RF feature importances), `pr_curve.png`, `roc_curve.png`, `confusion_*.png`.

**6. Algorithms.** Logistic Regression (L2, lbfgs) and Random Forest (CART trees with bagging).

**7. Why these.** The brief requires them. LR is explainable; RF captures rules such as "TRANSFER and drains the
balance".

**8. Run.** `python -m experiments.run_phase1 baselines --sample-size 200000`

**9. Test.** `python -m pytest tests/test_baselines.py -v`. It includes a hand-computed metric example: TP=1, FP=1,
FN=1 gives precision = recall = F1 = 0.5.

**10. Limitations.**
* The threshold is fixed at 0.5; tuning needs a validation split.
* No hyperparameter search yet.
* No XGBoost yet.
* Accuracy is shown but must never be the headline: with 0.13% fraud, "always legit" scores 99.87%.

**Reading the metrics (memorise this):**
* **Precision:** of the alerts raised, how many were fraud.
* **Recall:** of all fraud, how much we caught.
* **F1:** the balance between precision and recall.
* **PR-AUC:** precision-recall quality over all thresholds. A random model scores about the fraud rate (~0.0013), so
  compare against that, not against 0.5.

---

## Module 3 - Transaction graph (`src/graph_learning/graph_builder.py`)

**1. Problem.** Fraud often involves relationships (a mule account receiving from many victims). A table of single
transactions hides these links.

**2. Why required.** It is the foundation for any graph learning and tells us whether PaySim even has useful structure.

**3. Input.** The clean transaction table (up to `graph_max_edges` rows, default 50,000).

**4. Internally.**
```
 C123 --TRANSFER 181 (fraud)--> C456 --CASH_OUT 181 (fraud)--> ...
 C789 --PAYMENT 20--> M001 (merchant)
```
* Every account becomes a node; every transaction becomes a directed edge carrying step, type, amount and
  isFraud.
* `MultiDiGraph` lets the same pair of accounts transact several times.
* Then compute degrees, components, and fraud counts.

**5. Output.**
* `graph_stats.json`
* `degree_distribution.png` (log-log)
* `graph_edges.csv`, `graph_nodes.csv` and `transaction_graph.graphml` in `data/processed/<run>/`. The GraphML file
  opens in Gephi.

**6. Algorithms.** Graph construction; degree counting; weakly connected components (BFS-based in NetworkX).

**7. Why.** NetworkX is the simplest, best-documented Python graph library. It is enough for a 50k-edge sample.

**8. Run.** `python -m experiments.run_phase1 graph --graph-max-edges 50000`

**9. Test.** `python -m pytest tests/test_graph.py -v`. A hand-made 4-node graph checks node and edge counts,
multi-edges, merchant tagging, fraud counts and degrees.

**10. Limitations.**
* NetworkX is slow and memory-hungry for millions of edges, hence the cap.
* Sampled edges break up the graph further.
* PaySim labels are per transaction, so we **cannot** detect fraud rings or communities.
* PaySim senders mostly appear once, so the graph may be too sparse to help.

---

## Module 4 - Federated learning simulation (`src/federated_learning/`)

**1. Problem.** Banks cannot pool customer data, but each bank alone sees too little fraud. FL trains one shared
model without moving raw data to a central place.

**2. Why required.** It is the core idea of the project title.

**3. Input.** The training split (features + labels), the test split, and settings: clients (3), strategy
(Dirichlet alpha 0.5), rounds (10), local epochs (2), batch size 512, learning rate 0.01.

**4. Internally.**
```
Round t:
  Server --global weights--> Bank A, Bank B, Bank C
  each bank trains 2 epochs on ITS OWN rows
  banks --new weights + row count--> Server
  Server: global = (nA*wA + nB*wB + nC*wC) / (nA+nB+nC)
  Server evaluates global model on the held-out test set
```
Worked example of weighted averaging: Bank A has 300 rows and weight 0.0; Bank B has 100 rows and weight 4.0.
The global weight is (300*0 + 100*4)/400 = **1.0**. The bigger bank counts more. (This exact case is a unit test.)

**Non-IID partition (Dirichlet):** for fraud rows and legit rows separately, we draw random shares for the 3 banks
from a Dirichlet distribution. With alpha = 0.5 the shares are very uneven: one bank may get most of the fraud.
That imitates real banks with different customers. A larger alpha (e.g. 100) gives nearly equal, IID-like banks.

**5. Output.**
* `federated_metrics.json`:
  * partitions (rows and fraud per client)
  * per-round global test metrics
  * client losses
  * the final global model's metrics on each client's data
  * centralised and local-only references
* `fedavg_rounds.png`

**6. Algorithms.** FedAvg (McMahan et al. 2017) with sample-size weighting; Dirichlet label-skew partitioning
(Hsu et al. 2019); a small PyTorch MLP trained with Adam and class-weighted binary cross-entropy.

**7. Why.**
* FedAvg is the standard, simplest FL algorithm.
* Every client uses the **same** neural network shape, so averaging the weights number by number is mathematically
  meaningful.
* Averaging two Random Forests would not be, because their trees do not line up.

**8. Run.**
```powershell
python -m experiments.run_phase1 federated --partition dirichlet --alpha 0.5 --rounds 10
python -m experiments.run_phase1 federated --partition iid
```

**9. Test.** `python -m pytest tests/test_federated.py -v`. It checks:
* every row goes to exactly one client
* partitions are reproducible
* small alpha is more skewed than IID
* the weighted-average arithmetic
* mismatched models are rejected
* local training does not modify the global copy
* the full loop learns a separable toy signal

**10. Limitations (say these in the viva).**
* Everything runs in **one** Python process; no network.
* **No secure aggregation, no differential privacy, no encryption.** Model weights can leak information about
  training data.
* Clients are random partitions of a synthetic dataset, not banks.
* No client dropout or stragglers.
* FedAvg struggles under strong label skew (seen on the fixture). FedProx and other methods are future work.

---

## Additional - GNN feasibility (`src/graph_learning/gnn.py`)

**1. Problem.** Does adding graph information (who sent to whom) improve fraud detection on PaySim?

**2. Why required.** Before building a federated GNN (Phase II), we must check whether a GNN helps at all on this
data. Otherwise we would build an expensive model on an invalid premise.

**3. Input.** The clean table, the strict features and the train/test indices.

**4. Internally.**
1. Number every account.
2. Build the message-passing graph from **training** transactions only.
3. Give each account 5 features computed from training transactions: how many it sent and received, the amounts,
   and whether it is a merchant. No labels are used.
4. Two GraphSAGE-style layers: each account averages its neighbours' vectors (separately for senders and
   receivers) and mixes them with its own vector.
5. For each transaction, join [sender vector, receiver vector, transaction features] and score it with a small MLP.
6. Train the same MLP **without** the graph vectors as a control.

**5. Output.** `gnn_feasibility.json`: metrics for both models, and the percentage of test transactions whose sender
was never seen in training.

**6. Algorithm.** A directed GraphSAGE-style mean aggregator (GraphSAGE, Hamilton, Ying & Leskovec, NeurIPS 2017; not yet in our verified literature table, so verify before citing), implemented with
`index_add_`, for edge classification.

**7. Why.** GraphSAGE-style averaging is the simplest GNN that handles new nodes. Writing it in plain PyTorch
avoids installing PyTorch Geometric and keeps the maths visible.

**8. Run.** `python -m experiments.run_phase1 gnn --sample-size 200000`

**9. Test.** `python -m pytest tests/test_graph.py -v`. It covers the averaging maths on a 3-node example, checks that
the message-passing graph uses training edges only, and runs the GNN end to end.

**10. Limitations.**
* Full-batch training: memory grows with the sample size.
* No hyperparameter tuning.
* No neighbourhood sampling.
* On the fixture, 98% of test senders were unseen in training, so the graph gives them almost nothing. Real
  PaySim is expected to behave similarly. This must be measured.
* **The federated GNN is not implemented.**
