# Module 2: Conventional Fraud Detection

## 1. Objective
Develop conventional machine-learning models to identify fraudulent financial transactions using the PaySim dataset.

## 2. Models implemented
1. Logistic Regression
2. Random Forest

Both models were evaluated on a chronological train-test split using the strict feature set.

## 3. Dataset
- Source: PaySim synthetic mobile-money transactions
- Sample requested: 200,000
- Clean transactions: 199,776
- Fraudulent transactions: 241
- Overall fraud prevalence: approximately 0.121%
- Initial temporal training rows: 160,798
- Initial temporal test rows: 38,978
- Fraud cases in the initial test set: 127

## 4. Baseline model results

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Precision | 0.03249 | 0.99180 |
| Recall | 1.00000 | 0.95276 |
| F1-score | 0.06293 | 0.97189 |
| PR-AUC | 0.35639 | 0.99545 |
| ROC-AUC | 0.99095 | 0.99998 |

### Confusion matrices

Logistic Regression:
- True negatives: 35,069
- False positives: 3,782
- False negatives: 0
- True positives: 127

Random Forest:
- True negatives: 38,850
- False positives: 1
- False negatives: 6
- True positives: 121

Random Forest performed substantially better at the default 0.5 classification threshold on this test sample.

## 5. Feature importance

The most influential Random Forest features were:

| Feature | Importance |
|---|---:|
| amount_to_balance | 41.80% |
| orig_balance_before_log | 13.36% |
| type_CASH_IN | 9.22% |
| amount_log | 7.76% |
| dest_is_merchant | 6.91% |

## 6. Feature ablation experiment

The Random Forest model was evaluated again after removing amount_to_balance.

| Metric | Original Random Forest | Without amount_to_balance |
|---|---:|---:|
| Precision | 99.18% | 45.73% |
| Recall | 95.28% | 59.06% |
| F1-score | 97.19% | 51.55% |
| PR-AUC | 0.99545 | 0.57087 |
| ROC-AUC | 0.99998 | 0.99079 |

Without this feature, the model detected 75 of 127 fraud cases and missed 52.

This experiment shows strong dependence on amount_to_balance. It is a pre-transaction feature, not direct target leakage, but its predictive power may reflect PaySim's synthetic fraud-generation rules.

## 7. Decision-threshold experiment

A separate chronological fit-validation-test experiment was conducted.

| Partition | Transactions | Fraud cases |
|---|---:|---:|
| Fit | 124,565 | 97 |
| Validation | 36,233 | 17 |
| Final test | 38,978 | 127 |

- Threshold selected using validation F1: 0.589911
- Validation F1-score: 1.000
- Default threshold: 0.5

Both thresholds produced identical final-test predictions:
- Precision: 99.18%
- Recall: 95.28%
- F1-score: 97.19%
- False positives: 1
- False negatives: 6

The selected threshold did not improve final-test classification on this particular experiment. The validation set contained only 17 fraud cases, so its perfect F1-score should not be treated as proof of general performance.

The threshold experiment used a smaller fit partition than the original baseline. Its ranking metrics therefore belong to a separate model run and should not be directly compared with the original baseline's PR-AUC and ROC-AUC.

## 8. Testing
- Fraud-detection unit tests: 4 passed.
- Complete automated test suite: 39 passed.
- Full test execution time: 13.47 seconds.
- Environment: Windows, Python 3.13.14.

## 9. Limitations
1. PaySim is a synthetic dataset and does not represent all real banking fraud behaviour.
2. The dataset is highly imbalanced.
3. The model relies strongly on amount_to_balance.
4. The threshold validation set contains relatively few fraud cases.
5. These conventional models are centralised baselines; they do not implement federated graph learning or DUBIE.

## 10. Conclusion
The conventional fraud-detection module successfully implements Logistic Regression and Random Forest, evaluates their performance, analyses feature importance, performs a feature-ablation experiment and evaluates a validation-selected decision threshold.

Random Forest achieved an F1-score of 97.19% on the initial temporal test set. The ablation experiment revealed that its performance depends substantially on amount_to_balance, which must be considered when interpreting results and assessing generalisation.

This module establishes conventional machine-learning baselines for comparison with the graph-based and federated approaches in later modules.
