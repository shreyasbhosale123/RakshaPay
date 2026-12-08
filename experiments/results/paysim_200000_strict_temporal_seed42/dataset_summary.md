# Dataset summary report


- Source: `PaySim CSV (auto-detected in data/raw), sample_size=200000`
- Raw rows loaded: 199,776; after cleaning: 199,776
- Duplicate rows (raw): 0
- Missing values per column: {'step': 0, 'type': 0, 'amount': 0, 'nameOrig': 0, 'oldbalanceOrg': 0, 'newbalanceOrig': 0, 'nameDest': 0, 'oldbalanceDest': 0, 'newbalanceDest': 0, 'isFraud': 0, 'isFlaggedFraud': 0}
- Cleaning log: {'rows_in': 199776, 'removed_duplicates': 0, 'removed_missing': 0, 'removed_invalid': 0, 'rows_out': 199776}
- Fraud rows: 241 (0.121%); about 828 legitimate rows per fraud row
- Fraud outside TRANSFER/CASH_OUT: 0
- Fraud sent to merchants: 0
- isFlaggedFraud rows: 1 (recall of that rule: 0.41%)
- Unique senders: 199,763 (100.0% appear once)
- Unique receivers: 174,184; max receiver in-degree 7
- Accounts that are both sender and receiver: 13
- Step range: [1, 741]

## Rows and fraud by type

| type | rows | fraud |
|---|---:|---:|
| CASH_IN | 43,794 | 0 |
| CASH_OUT | 70,369 | 127 |
| DEBIT | 1,318 | 0 |
| PAYMENT | 67,498 | 0 |
| TRANSFER | 16,797 | 114 |
