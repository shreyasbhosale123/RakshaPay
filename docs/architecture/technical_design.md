# Technical Design - module level

## Module 1 - Dataset manager

**Loader (`loader.py`).** Reads the header first and rejects non-PaySim files. It counts the data rows by
streaming bytes, then reads the CSV in chunks of 500,000 rows and keeps each row with probability
`p = sample_size / total_rows` (Bernoulli sampling, `numpy.random.default_rng(seed)`).
* Memory is bounded by the chunk size plus the sample.
* It does not use `nrows`, because the file is ordered by time and the first rows would cover only the first days.

**Validation (`schema.py`).** Checks the 11 columns, numeric dtypes, a binary label and known transaction types.
Fatal problems raise `SchemaError`; minor issues come back as warnings.

**Cleaning (`cleaning.py`).** The steps run in order and each count is logged:
1. Normalise the type text.
2. Remove exact duplicates.
3. Remove rows with missing values.
4. Remove negative money values and unknown types.
5. Optionally keep only TRANSFER and CASH_OUT.

**Features (`features.py`).** Only row-wise transforms, so building features before the split cannot leak.
* Strict set (12 features): log amount, type one-hot (5), hour sin/cos, log sender balance before, sender-balance-zero
  flag, log(1 + amount/(balance+1)), receiver-is-merchant flag.
* Ablation set: adds 5 post-transaction or receiver-side balance features.

**Split (`split.py`).**
* `stratified` uses `train_test_split(stratify=y, random_state=seed)`.
* `temporal` trains on `step <= quantile(1 - test_size)` and tests on later steps.
* An overlap report counts shared rows and shared accounts.

## Module 2 - Baselines

| Model | Settings | Why |
|---|---|---|
| Logistic Regression | StandardScaler + LR, `class_weight="balanced"`, `max_iter=2000` | Interpretable linear reference; scaler is inside the pipeline, so it is fit on the training data only |
| Random Forest | 200 trees, max_depth 12, min_samples_leaf 2, `class_weight="balanced_subsample"` | Strong non-linear tabular baseline; Weber et al. 2019 found RF strong for AML |

Metrics use a decision threshold of 0.5 for precision, recall, F1 and the confusion matrix. PR-AUC (average
precision) and ROC-AUC are threshold-free. Threshold tuning is future work and must use a validation split, never
the test set.

## Module 3 - Graph

`networkx.MultiDiGraph`: node = account (`kind` = customer/merchant), edge = transaction
(`step`, `type`, `amount`, `isFraud`). A multigraph is used so repeated transactions between the same pair of
accounts keep separate labels. If there are more rows than `graph_max_edges`, a seeded random subset of rows is used.

Statistics:
* node and edge counts, density
* in-degree and out-degree (mean, max)
* percentage of nodes with total degree 1
* weakly connected components and the share of the largest one
* fraud edges, fraud rate, nodes touching fraud, fraud edges by type

Export: edge CSV, node CSV and GraphML in `data/processed/<run>/`.

## Module 4 - Federated learning

**Partitioning.**
* IID: a seeded permutation, split into N equal parts.
* Dirichlet (Hsu et al. 2019): for each class c, draw `p_c ~ Dir(alpha * 1_N)` and give class c's rows to clients
  in proportions `p_c`. It retries with seed+1, +2, ... until every client has at least 10 rows.

**Model.** `FraudMLP`: Linear(d, 32), ReLU, Linear(32, 32), ReLU, Linear(32, 1). It has no BatchNorm, because
BatchNorm's running statistics complicate averaging.

**Algorithm (weighted FedAvg).**
```
w_0 <- random init (seeded)
for t = 1..T:
    for each client k (in sequence, simulating parallel clients):
        w_k <- LocalTrain(copy of w_{t-1}, D_k, E epochs, Adam lr, BCE with pos_weight = neg_k/pos_k)
    w_t <- sum_k (n_k / sum_j n_j) * w_k
    evaluate w_t on the global test set
```
Each client computes its class weight from its own labels only.

References trained with the same total number of epochs (T x E):
* centralised: the same MLP trained on the pooled training data
* local-only: each client's MLP trained on its own data alone

## GNN feasibility

* **Graph tensors:** an account index; message-passing edges from **training transactions only**.
* **Node features (training edges only, no labels):** log out-count, log in-count, log out-amount, log in-amount,
  is_merchant.
* **Edge features:** the strict transaction features, standardised with training statistics.

**Layer** (directed GraphSAGE-style, mean aggregation via `index_add_`):
```
h' = ReLU( W_self h_v + W_in mean_{u->v} h_u + W_out mean_{v->w} h_w )
```

**Model.** 2 layers, then the edge score = MLP([h_src, h_dst, x_edge]). Full-batch Adam, BCE with pos_weight.

**Control.** An MLP on x_edge only. If the GNN is not better, the graph adds no measurable signal.

**Known limitation.** On PaySim-like data most test senders never appear in training (98% on the fixture), so their
node embeddings carry almost no information. This is the main feasibility risk.

## Error handling summary

| Situation | Behaviour |
|---|---|
| Dataset missing | `FileNotFoundError` with download instructions; the runner exits with code 2 |
| Wrong CSV | `ValueError` listing the missing columns |
| Non-binary label / non-numeric column | `SchemaError` |
| Too few fraud rows to stratify | `ValueError` asking for a larger sample |
| Single-class training data | `ValueError` |
| Mismatched model architectures in FedAvg | `ValueError` |
| Invalid alpha / clients / graph limit | `ValueError` |
