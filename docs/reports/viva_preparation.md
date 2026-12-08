# Viva Preparation - plain-English explanations and likely questions

## Part A - The ideas in simple words

**Fraud detection as classification.** Each transaction is a row. The model outputs a probability that the row is
fraud. We pick a threshold (0.5 for now) to turn that into "alert" or "no alert".

**Class imbalance.** In PaySim only about 1 in 770 transactions is fraud. A lazy model that never raises an alert is
99.87% accurate and useless. So we use:
* **Recall:** of all the fraud, how much did we catch?
* **Precision:** of our alerts, how many were real fraud?
* **PR-AUC:** quality across all thresholds. Random guessing scores about the fraud rate (~0.0013).

**Data leakage.** The model "sees the answer" through a feature. Example: `isFlaggedFraud` is the output of a fraud
rule. If we use it, we are copying a detector, not learning. Post-transaction balances are another risk: they
describe what happened *after* the transaction, and PaySim's bookkeeping differs for fraud rows.

**Federated learning (FL).** Instead of sending data to the model, we send the model to the data.
```
 Server: "here is the current model"  -->  Bank A, Bank B, Bank C
 Each bank improves the model on its own data
 Banks send back only the improved model numbers (weights)
 Server averages them (bigger banks count more) --> new model.  Repeat = "rounds".
```

**Why weighted averaging is valid only for the same architecture.** A neural network is a list of numbers in fixed
positions. If every bank uses the same network shape, position 17 means the same thing everywhere, so averaging
position 17 makes sense. Two Random Forests have different trees, and there is no "position 17" to average.

**IID vs non-IID.** IID means every bank's data looks the same. Non-IID means banks differ: one bank may see lots of
fraud, another almost none. We simulate this with a Dirichlet distribution; smaller alpha means more unequal banks.

**Graph.** Accounts are dots (nodes) and transactions are arrows (edges). Fraud labels are on arrows, so our task is
**edge classification**.

**GNN (graph neural network).** Each account looks at its neighbours, averages their information and updates its own
description. After 2 layers it "knows" about accounts 2 hops away. A transaction is then scored using both
accounts' descriptions plus the transaction's own features.

## Part B - Likely examiner questions

**Q1. Is combining FL and GNNs for fraud new?**
No. Several papers do it (e.g. Tang & Liang 2024 in Expert Systems with Applications; Suzumura et al. 2019 preprint;
FinGraphFL 2025). Our current aim is a careful, leakage-controlled, reproducible evaluation on PaySim under non-IID
settings. The final contribution will be fixed after the full literature review.

**Q2. Does your system preserve privacy?**
Not formally. Raw rows stay inside client objects, but the shared weights can leak information: Zhu et al. 2019
reconstructed training data from gradients, and Melis et al. 2019 and Nasr et al. 2019 inferred membership and
properties. We have no secure aggregation and no differential privacy yet. These are Phase-II items.

**Q3. Are your clients real banks?**
No. They are random partitions of a synthetic dataset. PaySim has no bank field.

**Q4. Why PaySim?**
It is public, labelled, transaction-level and large, and it has account ids, so a graph can be built. Real bank data
is not available to students. Limitations: it is synthetic, has one fraud pattern, and most senders appear once.

**Q5. Why not use `newbalanceOrig`?**
It is a post-transaction value, and simulator artefacts in fraud rows make it suspiciously predictive. We keep it
only in an ablation to measure that effect.

**Q6. Why is accuracy not your main metric?**
See imbalance above. A 99.87%-accurate model can catch zero fraud.

**Q7. Why Random Forest and Logistic Regression?**
LR is the simplest interpretable reference. RF is a strong tabular model, and in Weber et al. 2019 it beat a GCN on
Elliptic, so it is a fair, hard baseline.

**Q8. How do you avoid leakage in the split?**
Features are row-wise, so no dataset statistics are involved. The scaler is fit inside the model pipeline on
training data only. The split is stratified and seeded. The GNN's message-passing graph and node features use
training transactions only. A temporal-split option is also available.

**Q9. What is FedAvg's formula?**
`w_global = sum over clients k of (n_k / n) * w_k`, where n_k is client k's number of training rows.

**Q10. What happens if one bank has no fraud?**
Its local class weight defaults to 1, and its update pushes the model toward "always legit". Under strong skew
FedAvg can underperform. That is a known non-IID problem (Zhao et al. 2018) and motivates FedProx-type methods.

**Q11. Why did you not use PyTorch Geometric or Flower?**
They are not needed yet. Our GNN layer is a few lines of PyTorch, which keeps it explainable and avoids
compatibility problems with Python 3.13 on Windows. Flower helps when clients are separate processes or machines,
which is a later step.

**Q12. Can PaySim detect fraud rings?**
No. Labels are per transaction; there are no ring or group labels. We do not claim ring detection.

**Q13. What are your actual results?**
Answer only with numbers from `experiments/results/paysim_*` runs on the real dataset. Never quote numbers from
`FIXTURE_*` folders; they come from synthetic test data.

**Q14. What is non-trivial in your implementation?**
* The chunked reproducible sampler.
* The leakage-controlled feature protocol, with written reasons and an ablation.
* The FedAvg simulation that keeps data inside clients and compares against centralised and local-only training.
* The GNN feasibility test with a no-graph control model.

**Q15. What will you do in Phase II?**
* A federated GNN.
* FedProx and other non-IID-robust aggregation.
* DP or secure aggregation, with a privacy evaluation.
* Possibly AMLworld as a second dataset.
* The finalised contribution.

## Part C - Things never to say

* "Our system guarantees privacy."
* "We are the first to use federated GNNs for fraud."
* "We detect cross-bank fraud rings."
* "99.9% accuracy" (as a headline).
* Any number from the synthetic fixture presented as a result.
