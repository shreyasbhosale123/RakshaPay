# System Architecture - RakshaPay Phase-I

## 1. Big picture

RakshaPay Phase-I is a single Python program with separate modules. "Clients" and "server" are Python objects
in **one process**. They simulate institutions; they do not communicate over a network.

```
                 +------------------------------+
 PaySim CSV ---> | Module 1  Dataset Manager    |---> dataset_summary.md/json
 (data/raw)      | load > validate > clean >    |
 or FIXTURE      | features > split             |
                 +--------------+---------------+
                                | X_train, y_train, X_test, y_test, clean table
          +---------------------+----------------------+----------------------+
          v                     v                      v                      v
 +-----------------+  +-------------------+  +----------------------+  +-------------------+
 | Module 2        |  | Module 3          |  | Module 4             |  | GNN feasibility   |
 | LR / RF         |  | NetworkX graph    |  | Partition -> clients |  | train-edge graph  |
 | baselines       |  | stats, export     |  | local train -> FedAvg|  | GNN vs edge-MLP   |
 +--------+--------+  +---------+---------+  +----------+-----------+  +---------+---------+
          v                     v                       v                        v
   baseline_metrics.json  graph_stats.json      federated_metrics.json    gnn_feasibility.json
   PR/ROC/confusion PNG   degree plot, GraphML  fedavg_rounds.png
                     (all written to experiments/results/<run_name>/)
```

## 2. Components

| Component | Code | Responsibility |
|---|---|---|
| Configuration | `src/config.py`, `configs/default.json` | One place for paths and settings |
| Dataset manager | `src/preprocessing/*` | Loading, sampling, validation, cleaning, features, split, report, fixture |
| Baselines | `src/fraud_detection/*` | Conventional models and all metric/plot code |
| Graph builder | `src/graph_learning/graph_builder.py` | Transaction multigraph, statistics, export |
| GNN prototype | `src/graph_learning/gnn.py` | Graph tensors, directed GraphSAGE-style layers, edge classifier |
| FL simulation | `src/federated_learning/*` | Partitioning, client objects, FedAvg server loop |
| Runner | `experiments/run_phase1.py` | Command-line entry point; connects the modules; records run info |
| Tests | `tests/*` | Unit and smoke tests |

## 3. Federated data flow (Module 4)

```
           TRAIN split only
                 |
        partition (iid / Dirichlet)
       /         |          \
  Client 0   Client 1   Client 2      <- raw rows stay inside each client object
     |  ^       |  ^       |  ^
 w_k,n_k| |w_g  |  |       |  |       <- only weights (w) and sample counts (n) move
     v  |       v  |       v  |
        +--------------------+
        |  Server: FedAvg    |  w_g = sum_k (n_k/n) * w_k
        +---------+----------+
                  |
           evaluate on TEST split (never used for training)
```

## 4. Key design decisions

| Decision | Reason |
|---|---|
| Files, not a database | Batch experiments on one CSV; nothing to persist (see dataset analysis, section 4) |
| PyTorch MLP for FL | Identical parameter tensors on every client make averaging valid; CPU-friendly |
| No shared scaler in FL | Row-wise transforms (log1p, one-hot) need no global statistics, so clients share nothing but weights |
| Plain-PyTorch GNN, not PyG | Avoids an extra dependency; the algorithm stays visible; PyG can be adopted in Phase II |
| NetworkX for the graph | Simple API for statistics and export; limited by memory, hence `graph_max_edges` |
| Flower not used yet | A single-process simulation is enough for Phase I; Flower is worth adopting when clients run as separate processes |

## 5. Security and privacy position

The prototype **does not** provide privacy guarantees. It only demonstrates the data-flow constraint (raw data stays
in client objects). Weights can leak information (gradient inversion, membership inference). Secure aggregation
and differential privacy are planned Phase-II topics.
