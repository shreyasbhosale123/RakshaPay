# Activity diagram - full pipeline run

Flow of 'python -m experiments.run_phase1 all'.

```mermaid
flowchart TD
    A([Start]) --> B{--fixture?}
    B -- yes --> C[Generate synthetic fixture<br/>mark run as FIXTURE]
    B -- no --> D{PaySim CSV found?}
    D -- no --> X([Print download instructions, exit code 2])
    D -- yes --> E[Chunked seeded sampling]
    C --> F[Validate schema]
    E --> F
    F --> G[Clean data and log removals]
    G --> H[Write dataset summary]
    H --> I[Build strict features]
    I --> J[Stratified split]
    J --> K[Train LR and RF, save metrics and plots]
    K --> L[Build graph up to max edges, stats, export]
    L --> M[Partition train data, run FedAvg rounds]
    M --> N[Centralised and local-only references]
    N --> O[GNN vs edge-only MLP]
    O --> P[Write run_info.json]
    P --> Q([End])
```
