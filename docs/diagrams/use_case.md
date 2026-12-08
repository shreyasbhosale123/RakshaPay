# Use case diagram

Mermaid has no native use-case diagram, so actors and use cases are drawn as a flowchart.

```mermaid
flowchart LR
    R(["Researcher / student"])
    E(["Examiner / guide"])
    subgraph SYS["RakshaPay Phase-I prototype"]
        UC1([Prepare dataset and view summary])
        UC2([Train and compare baselines])
        UC3([Build and inspect transaction graph])
        UC4([Run federated simulation])
        UC5([Run GNN feasibility check])
        UC6([Run unit tests])
        UC7([Review results and plots])
    end
    R --> UC1 & UC2 & UC3 & UC4 & UC5 & UC6
    E --> UC7
    R --> UC7
    UC2 -. includes .-> UC1
    UC3 -. includes .-> UC1
    UC4 -. includes .-> UC1
    UC5 -. includes .-> UC1
```
