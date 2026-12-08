# Sequence diagram - one FedAvg experiment

What happens between the runner, the server loop and the clients.

```mermaid
sequenceDiagram
    participant R as Runner
    participant S as Server (FedAvg loop)
    participant C1 as Client 0
    participant C2 as Client 1
    participant C3 as Client 2
    R->>R: partition TRAIN split (Dirichlet, seed)
    R->>C1: create with its own rows
    R->>C2: create with its own rows
    R->>C3: create with its own rows
    R->>S: start(clients, test set, rounds T)
    S->>S: initialise global weights w0
    loop round t = 1..T
        S->>C1: copy of global weights
        S->>C2: copy of global weights
        S->>C3: copy of global weights
        C1-->>S: local weights w1, n1
        C2-->>S: local weights w2, n2
        C3-->>S: local weights w3, n3
        S->>S: w = sum(nk/n * wk)
        S->>S: evaluate w on TEST set, record metrics
    end
    S-->>R: history, final metrics, client metrics
    R->>R: train centralised and local-only references
    R->>R: save federated_metrics.json and plot
```
