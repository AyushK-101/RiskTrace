# Exploratory multi-seed comparison

Run in Kaggle using repository commit `bc134423bc5baf84440aa7249a7b8cbaec13510d`, seeds 11, 23, 42, CPU, scikit-learn 1.6.1, PyTorch 2.11.0. Train steps 1–30, validation 31–34, test 35–49. This test period was inspected previously, so these are exploratory comparisons, not independent confirmation. Dataset labels are available for a subset only. The time steps are correlated and the three seed runs do not form a confidence interval.

Both neural and logistic preprocessing fit median imputation and scaling on labeled training nodes. Random forest uses median imputation only. Unknown nodes are excluded from supervised loss and metrics but participate in graph message passing. All models use zero-based CSV columns 2–21, omitting the publisher-flagged future-leaking address and aggregated feature ranges. Features remain incompletely documented and graph snapshots are retrospective. The GraphSAGE and forest are different model families, not a causal test of graph benefit alone.

| Model | Test AP seed 11 | seed 23 | seed 42 | Mean |
|---|---:|---:|---:|---:|
| Dummy | 0.0650 | 0.0650 | 0.0650 | 0.0650 |
| Logistic regression | 0.0996 | 0.0996 | 0.0996 | 0.0996 |
| Random forest | 0.5623 | 0.5494 | 0.5730 | 0.5616 |
| GraphSAGE | 0.4796 | 0.4711 | 0.5025 | 0.4844 |

Average precision (AP) summarizes ranking quality; higher is better. The seed range indicates variation from model randomness, not uncertainty about the population. The forest outperformed GraphSAGE on pooled AP for each seed in this setup.

## Test-step analysis

Each AP is the mean over the three seeds for the same time slice. Counts include labeled transactions only; positive counts are dataset annotations. Low positive counts make per-slice AP volatile, and prevalence differs between slices. Pooled AP is not the unweighted mean of the per-step APs.

| Step | Labeled n | Positive n | Forest AP | GraphSAGE AP |
|---:|---:|---:|---:|---:|
| 35 | 1341 | 182 | 0.8960 | 0.7875 |
| 36 | 1708 | 33 | 0.8585 | 0.5791 |
| 37 | 498 | 40 | 0.6277 | 0.5160 |
| 38 | 756 | 111 | 0.8860 | 0.6525 |
| 39 | 1183 | 81 | 0.5976 | 0.4544 |
| 40 | 1211 | 112 | 0.3699 | 0.4398 |
| 41 | 1132 | 116 | 0.6420 | 0.5659 |
| 42 | 2154 | 239 | 0.6299 | 0.7339 |
| 43 | 1370 | 24 | 0.0200 | 0.0322 |
| 44 | 1591 | 24 | 0.0294 | 0.0196 |
| 45 | 1221 | 5 | 0.0128 | 0.0048 |
| 46 | 712 | 2 | 0.2249 | 0.0055 |
| 47 | 846 | 22 | 0.0272 | 0.0321 |
| 48 | 471 | 36 | 0.0718 | 0.1059 |
| 49 | 476 | 56 | 0.1662 | 0.1258 |

The forest leads in 10 of 15 slices; GraphSAGE leads in steps 40, 42, 43, 47, and 48. The decrease in later-slice AP merits investigation but cannot be attributed to drift alone from these results: prevalence, selection into the labeled subset, and sample sizes also change. In particular step 46 has only two positive labels. The data publisher's feature-availability warning, lack of a new untouched holdout, lack of calibration validation, and difference between cryptocurrency data and PayPal payments preclude operational claims. A graph score is not a causal explanation. A separate frozen dataset and an evaluated evidence assistant are still needed.

The comparison code writes per-seed JSONs in the Kaggle working directory; this table was transcribed from the notebook's displayed aggregate output. The notebook draft contains the run and analysis cells, but Kaggle's working files are ephemeral unless saved as a version. Check dataset license before redistributing derived artifacts.

