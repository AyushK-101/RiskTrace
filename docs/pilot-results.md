# Kaggle exploratory model pilot

Run in a Kaggle notebook on the Elliptic dataset, with scikit-learn 1.6.1 and PyTorch 2.11.0+cpu. This is a single-seed, exploratory run, not a production assessment or an exact replication of the Elliptic paper. The test window has been examined; it is no longer an untouched holdout for future model development. The code was run interactively in a Kaggle draft; reproducibility and licensed publication of artifacts remain to be established.

Inputs: zero-based CSV columns 2–21 (20 numeric features), deliberately omitting time step, flagged address features and all precomputed neighbor-aggregate features, with a conservative extra boundary omission. Exact semantics of the retained features are not fully documented. The data publisher warns that feature ranges f23–f94 and f131–f166 use future activity. Graph inference uses observed within-window topology; neither this subset nor the graph observation model establishes real-time availability. Class unknown is excluded from supervised loss and metrics, though unknown graph nodes provide context. Split: steps 1–30 training, 31–34 validation, 35–49 test. Threshold maximizes validation F1. Test: 16,670 labeled transactions, 1,083 positive. Positives are the dataset's illicit annotations, not PayPal fraud.

| Model | Validation AP | Test AP | Test precision | Test recall | Test F1 | Test confusion matrix (TN, FP; FN, TP) |
|---|---:|---:|---:|---:|---:|---|
| Prior dummy | 0.1700 | 0.0650 | 0.0650 | 1.0000 | 0.1220 | [[0, 15587], [0, 1083]] |
| Logistic regression | 0.2060 | 0.1000 | 0.1240 | 0.8107 | 0.2150 | [[9382, 6205], [205, 878]] |
| Random forest | 0.6508 | 0.5730 | 0.7178 | 0.5402 | 0.6164 | [[15357, 230], [498, 585]] |
| Directed GraphSAGE | 0.6093 | 0.4709 | 0.4932 | 0.5032 | 0.4982 | [[15027, 560], [538, 545]] |

The random forest exceeded GraphSAGE in this run; this does not prove it will generalize better across different windows, seeds, or data. The models did not use identical preprocessing populations: the graph scaler was fit on all training-window nodes including unknowns; tabular scalers were fit on labeled training nodes. This is a methodological difference, not evidence of graph benefit or harm. No uncertainty intervals, external validation, causal explanations, or agent evaluation were produced. Aggregate reporting is provided for research; raw data is not included. Check dataset terms before redistributing data or derivative artifacts.

