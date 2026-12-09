# Module 4: Graph Neural Network Fraud Detection

## 1. Objective
Implement a Graph Neural Network for transaction-level fraud detection using account relationships and transaction features.

## 2. Architecture
RakshaPay implements a two-layer directed GraphSAGE-style model using plain PyTorch.

The architecture contains:
1. Account node feature preparation.
2. Directed mean-neighbour aggregation.
3. Two GraphSAGE message-passing layers.
4. Sender and receiver embeddings.
5. Transaction classification head.
6. Fraud probability prediction.

The transaction classification head receives sender embedding, receiver embedding and transaction features.

## 3. Leakage prevention
- Message-passing graph contains training transactions only.
- Node activity features are calculated using training transactions only.
- Edge-feature scaling uses training statistics only.
- Test labels are used only for final evaluation.

## 4. Dataset and experimental setup
- Dataset: PaySim synthetic mobile-money transactions.
- Requested sample: 200,000.
- Clean sampled rows: 199,776.
- Fraud cases: 241.
- Training transactions: 160,798.
- Test transactions: 38,978.
- Fraud cases in test set: 127.
- Split: Chronological temporal split.
- GNN architecture: Two-layer directed GraphSAGE.
- Hidden dimension: 32.
- Training epochs: 30.
- Framework: PyTorch CPU.

## 5. Models compared

### A. GraphSAGE GNN
Uses account node features, directed neighbour aggregation and transaction features.

### B. Edge-only MLP
Uses the same transaction features without graph message passing. This acts as a non-graph control model.

### C. Random Forest
The conventional fraud-detection baseline from Module 2 is included as a reference benchmark.

## 6. Experimental results

| Metric | GraphSAGE GNN | Edge-only MLP | Random Forest |
|---|---:|---:|---:|
| Precision | 0.00884 | 0.03999 | 0.99180 |
| Recall | 1.00000 | 0.97638 | 0.95276 |
| F1-score | 0.01753 | 0.07683 | 0.97189 |
| PR-AUC | 0.27226 | 0.31986 | 0.99545 |
| ROC-AUC | 0.97547 | 0.99103 | 0.99998 |

The Random Forest results are from Module 2. The GNN and Edge-only MLP results are from the Module 4 experiment.

These results are descriptive comparisons; the model pipelines are not identical in architecture or feature representation.

### Confusion matrices

GraphSAGE GNN:
- True negatives: 24,618
- False positives: 14,233
- False negatives: 0
- True positives: 127

Edge-only MLP:
- True negatives: 35,874
- False positives: 2,977
- False negatives: 3
- True positives: 124

Random Forest:
- True negatives: 38,850
- False positives: 1
- False negatives: 6
- True positives: 121

All three results use a classification threshold of 0.5.

## 7. Account-history diagnostics

The corrected diagnostic uses training-derived incoming and outgoing account activity.

Results for the 200,000-row experiment:

| Diagnostic | Result |
|---|---:|
| Test edges with unseen sender | 99.9769% |
| Sender without prior outgoing transaction | 99.9872% |
| Test edges with unseen receiver | 88.3473% |
| Both endpoints seen in training | 0.0000% |
| At least one endpoint seen | 11.6758% |
| Both endpoints unseen | 88.3242% |

A separate full PaySim streaming audit processed 6,362,620 transactions.

Full dataset audit:
- Training rows: 5,113,884
- Test rows: 1,248,736
- Test fraud cases: 4,250
- Test senders seen in training: 0.248%
- Test receivers seen in training: 51.778%
- Both endpoints seen: 0.128%
- At least one endpoint seen: 51.899%

The full-data audit uses its own chronological split and should not be confused with the 200,000-row sampled experiment.

## 8. Interpretation
The GNN successfully trains and performs transaction-level fraud prediction.

However, the current GNN does not outperform the Edge-only MLP or the Random Forest benchmark.

Its low precision and F1-score indicate many false fraud alerts at the default threshold.

The account-history diagnostics reveal that the sampled temporal test graph has extremely limited historical account activity. This restricts the usefulness of message passing.

## 9. Limitations
1. PaySim is a synthetic financial dataset.
2. Random transaction sampling reduces repeated account relationships.
3. Most temporal test senders have no training history.
4. The current GNN experiment does not demonstrate a performance improvement from graph message passing.
5. The current implementation is a prototype, not a production fraud-detection system.
6. Improved graph-history construction, threshold selection and additional experiments remain future work.

## 10. Testing
The complete project automated test suite was executed on Windows with Python 3.13.14.

Result: 44 tests passed.

Graph-specific tests: 7 passed.

## 11. Conclusion
The module successfully implements a two-layer directed GraphSAGE-style transaction classifier and an Edge-only MLP control.

It evaluates both models on a chronological PaySim sample, reports fraud-detection metrics and investigates account-history availability.

The experiments reveal that the current sampled temporal graph provides limited historical account context and that the current GNN does not outperform the conventional baselines.

These findings establish a reproducible starting point for improving graph-history construction and evaluating federated graph learning in subsequent modules.
