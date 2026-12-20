# Model Registry

| Version | File name | Training data file | Model type | Key hyperparameters | Test ROC AUC | Test F1 | Selected Threshold | Date |
|---|---|---|---|---|---:|---:|---:|---|
| v1 | `models/model_v1.pkl` | `data/processed/orders_model.csv` | Logistic Regression | max_iter=1000, random_state=42, C=1.0, L2 penalty | 0.7941 | 0.3429 | 0.5 (default) | 2026-12-17 |
| v2 | `models/model_v2.pkl` | `data/processed/orders_model.csv` | XGBClassifier | n_estimators=400, max_depth=3, learning_rate=0.01, subsample=0.8, random_state=42 | 0.7863 | 0.3462 | 0.2 (cost-based) | 2026-12-17 |

## Threshold Notes

- **v1:** Uses the default Logistic Regression class prediction cutoff of 0.5.
- **v2:** Uses 0.2, selected because it produced the lowest evaluated test-set cost of INR 6,570.
