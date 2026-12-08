# DFD Level 0 (context diagram)

The whole prototype as one process.

```mermaid
flowchart LR
    U(["Researcher / team member"]) -- "command + configuration" --> P(("0<br/>RakshaPay<br/>Phase-I prototype"))
    K(["Kaggle PaySim dataset"]) -- "transaction CSV" --> P
    P -- "metrics, plots, reports" --> U
    P -- "exported graph files" --> D[("data/processed")]
```
