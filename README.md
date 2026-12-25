# RiskTrace

An interactive, synthetic transaction investigation demo. Open [index.html](index.html) in a browser; no installation, API key, or paid service is needed. Select a case to see its directed graph and evidence-linked summary. The sparse example demonstrates abstention.

## Status

This is an early interface prototype, not the completed research system. Scores, transactions and evidence are fictional. The summary is deterministic; the public demo has no trained classifier, LLM, agent, backend, or real transactions. Separate exploratory model experiments were run in Kaggle; see [pilot results](docs/pilot-results.md). The demo does not make financial decisions or prove wrongdoing. It is not affiliated with PayPal.

The intended next milestones are licensed acquisition and audit of the [Elliptic dataset](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set), leakage-safe temporal model training and evaluation, bounded evidence retrieval, a verifiable tool-calling agent, and a held-out benchmark. See the [research paper](https://arxiv.org/abs/1908.02591) for context. Do not commit raw data without confirming its terms.

## Publishing

The site is static and can be published free with GitHub Pages from the repository root. Once enabled, add the resulting URL here as the demo link.

## Research pipeline (experimental)

A data audit and temporal tabular baselines are implemented in `risktrace/`. Related exploratory models were run interactively in Kaggle; see [pilot results](docs/pilot-results.md). Obtain the dataset directly from Kaggle after reviewing its terms; place the three CSV files in `data/raw/` and keep them out of Git. Use Python 3.11+ and install with `pip install -e .`. Run:

```bash
python -m risktrace.audit data/raw --output artifacts/audit.json
python -m risktrace.baselines data/raw --local-feature-count N --output artifacts/baselines.json
```

Replace `N` with the local feature count verified from the dataset documentation. The code excludes unknown labels, fits preprocessing on training only, selects F1 thresholds on validation, and evaluates on a later test period. The exact schema and feature positions still need validation against the actual downloaded edition. Avoid repeated test-set tuning. An initial GraphSAGE implementation is available; a related implementation was run as a Kaggle pilot; a real agent, benchmark, and production API are not implemented.

The bounded graph retrieval module can be checked without third-party dependencies:

```bash
python -m unittest discover -s tests -v
```

It restricts traversal to the case's time step, preserves flow direction, and reports truncation. It is not yet connected to the browser demo or a live evidence store.

## Kaggle research notebook

Import [the Kaggle notebook](notebooks/kaggle_research.ipynb), attach the original Elliptic dataset with **Add Input**, and enable notebook internet for the initial repository clone. Run the audit first, verify dataset terms and local-feature positions, and set `LOCAL_FEATURE_COUNT` only after confirmation. Experiment outputs go to `/kaggle/working/risktrace-results` and include input checksums. Run the test split only after freezing the experiment. The repository notebook has not yet been run end to end; an interactive Kaggle pilot used related code, documented in the pilot results. It requires PyTorch plus the existing baseline dependencies in the notebook environment.


## Feature availability warning and pilot protocol

The [dataset publisher's data card](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set) identifies future information in address features f23–f94 and forward-neighbor features f131–f166. The Kaggle pilot uses zero-based CSV columns 2–21 (20 numeric columns), excludes the timestamp, the flagged address range and all aggregate features, and omits an additional boundary column conservatively. The publisher does not fully specify feature semantics; this does not establish transaction-time availability. Graphs represent end-of-window context and results are retrospective. The split was inspected before running test scores; the reported initial run is exploratory and cannot serve as a fresh untouched holdout for subsequent tuning.

## Multi-seed comparison

The exploratory command `python -m risktrace.compare data/raw --output artifacts/comparison` runs seeds 11, 23, and 42 with fixed hyperparameters and emits pooled and per-time-step results. Both graph and tabular preprocessing now fit on labeled training nodes only; unknown training nodes may still participate in graph message passing. Per-time AP is null when either class is absent. Seed variation is not a confidence interval, time slices are correlated, and the previously inspected test split is exploratory. The code and Kaggle notebook require PyTorch. Do not interpret results as an independent final test or real-time performance.

The completed exploratory comparison is documented in [multi-seed results](docs/multiseed-results.md), including all 15 test time slices and their labeled-positive counts.

