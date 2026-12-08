# System architecture

Modules of the Phase-I prototype and the files they produce.

```mermaid
flowchart TB
    CSV[("PaySim CSV<br/>data/raw")] --> M1
    FIX[["Synthetic fixture<br/>tests / pipeline check only"]] -.-> M1
    CFG["configs/default.json<br/>+ CLI options"] --> RUN["experiments/run_phase1.py"]
    RUN --> M1
    subgraph M1["Module 1: Dataset manager"]
        L[Load and sample] --> V[Validate schema] --> C[Clean] --> F[Build features] --> S[Train/test split]
    end
    M1 --> REP["dataset_summary.md/json"]
    S --> M2["Module 2: LR and RF baselines"]
    S --> M3["Module 3: Transaction graph"]
    S --> M4["Module 4: FL simulation"]
    S --> G["GNN feasibility"]
    M2 --> R2["baseline_metrics.json<br/>PR / ROC / confusion plots"]
    M3 --> R3["graph_stats.json, degree plot<br/>GraphML export (data/processed)"]
    M4 --> R4["federated_metrics.json<br/>fedavg_rounds.png"]
    G --> R5["gnn_feasibility.json"]
```
