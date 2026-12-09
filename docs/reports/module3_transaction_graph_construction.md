# Module 3: Transaction Graph Construction and Partitioning

## 1. Objective
Represent financial transactions as directed graphs and distribute customer accounts across three simulated financial institutions.

## 2. Graph representation
- Nodes represent customer or merchant accounts.
- Directed edges represent transactions from sender to receiver.
- Multiple transactions between the same accounts are preserved.
- Transaction edges contain time step, type, amount and fraud label.

## 3. Graph construction experiment
Dataset: PaySim
Clean sampled transactions: 199,776
Graph edge limit: 50,000

Observed graph statistics:
- Nodes: 98,127
- Edges: 50,000
- Fraud edges: 71
- Weakly connected components: 48,127

The graph was constructed from a reproducible random edge sample. It is a feasibility graph, not the complete PaySim transaction graph.

## 4. Three-institution partitioning
Three simulated institutions were created using seeded balanced random assignment of customer account IDs.

Fraud labels were not used to assign account ownership.

PaySim does not provide real financial institution ownership. Therefore, these assignments are experimental simulations, not real bank partitions.

Customer accounts assigned: 81,245

| Institution | Customer accounts |
|---|---:|
| Institution 1 | 27,082 |
| Institution 2 | 27,082 |
| Institution 3 | 27,081 |

## 5. Transaction classification

| Category | Transactions |
|---|---:|
| Internal transactions | 11,071 |
| Cross-institution boundary transactions | 22,047 |
| Merchant external transactions | 16,882 |
| Total | 50,000 |

A boundary transaction is a customer-to-customer transaction where sender and receiver belong to different simulated institutions.

Merchant interactions are counted separately.

## 6. Institution-level results

| Institution | Internal edges | Boundary edges | Merchant edges | Fraud edges |
|---|---:|---:|---:|---:|
| Institution 1 | 3,635 | 7,292 | 5,650 | 22 |
| Institution 2 | 3,693 | 7,381 | 5,649 | 29 |
| Institution 3 | 3,743 | 7,374 | 5,583 | 20 |

Each institution's exported local graph includes owned customer accounts and remote endpoint placeholders where required.

## 7. Generated outputs

- account_assignments.csv
- annotated_transaction_edges.csv
- boundary_edges.csv
- institution_1_edges.csv
- institution_2_edges.csv
- institution_3_edges.csv
- institution_1_graph.graphml
- institution_2_graph.graphml
- institution_3_graph.graphml
- partition_summary.json

## 8. Testing
- Original graph tests: passed.
- Graph partition tests: passed.
- Combined graph-related tests: 12 passed.

## 9. Limitations
1. Institution ownership is simulated and is not supplied by PaySim.
2. The graph is limited to a random sample of 50,000 transaction edges.
3. Random account assignment does not reproduce actual banking relationships.
4. High fragmentation is observed in the sampled graph.
5. This module constructs and partitions graphs; federated GNN training and selective boundary embedding exchange belong to later modules.

## 10. Conclusion
The module successfully constructs a directed transaction graph, calculates graph statistics, assigns customer accounts to three simulated institutions, identifies internal and boundary transactions, and exports institution-specific graph representations.

It establishes the graph-partitioning foundation required for subsequent federated graph learning and DUBIE development.
