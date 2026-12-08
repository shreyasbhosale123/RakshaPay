# DFD Level 1

The main processes inside the prototype and the data stores between them.

```mermaid
flowchart LR
    K(["PaySim CSV"]) --> P1(("1.0<br/>Load and validate"))
    P1 -- "raw sample" --> P2(("2.0<br/>Clean and engineer features"))
    P2 -- "feature matrix + labels" --> P3(("3.0<br/>Split train/test"))
    P3 -- "train / test" --> P4(("4.0<br/>Train baselines"))
    P3 -- "clean transactions" --> P5(("5.0<br/>Build graph"))
    P3 -- "train split" --> P6(("6.0<br/>Partition to clients"))
    P6 -- "client partitions" --> P7(("7.0<br/>Local training"))
    P7 -- "weights + sample counts" --> P8(("8.0<br/>FedAvg aggregation"))
    P8 -- "global weights" --> P7
    P3 -- "test split" --> P9(("9.0<br/>Evaluate"))
    P4 --> P9
    P8 --> P9
    P5 --> D1[("D1 data/processed<br/>graph exports")]
    P2 --> D2[("D2 experiments/results<br/>reports")]
    P9 --> D2
```
