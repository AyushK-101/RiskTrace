# RiskTrace

**[Open the interactive demo](https://ayushk-101.github.io/RiskTrace/)** · [Research results](docs/multiseed-results.md) · [Kaggle notebook](notebooks/kaggle_research.ipynb)

A model can rank a transaction, but an investigator still needs to understand what is connected to it. RiskTrace explores both sides of that problem: an experimental comparison on **real historical Elliptic Bitcoin data**, and a **fictional interactive walkthrough** of how graph evidence could be reviewed.

In the [demo](https://ayushk-101.github.io/RiskTrace/), choose a case, follow the directed links, and open the source records behind the notes. Try the isolated case to see an insufficient-evidence outcome. The case data and displayed scores are invented; the browser does not load the research dataset or run the trained models.

The browser workflow deterministically traverses a case's fictional graph with limits of two hops, 40 nodes and 80 edges, preserves flow direction, and identifies truncation. Its notes are generated from the retrieved records. A separate experimental local-model tool-calling prototype and read-only SQLite evidence loader are available in Python; they are not connected to the public demo and have not been evaluated with a real model. This is an independent research project, not a production investigation tool or proof of wrongdoing, and is not affiliated with PayPal.

## Research findings

We compared models on the real [Elliptic Bitcoin dataset](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set) using chronological training (steps 1–30), validation (31–34), and test (35–49) windows. With fixed settings across seeds 11, 23, and 42, the random forest achieved mean pooled average precision **0.5616**, compared with **0.4844** for GraphSAGE. The forest ranked higher in all three pooled runs; performance varied substantially across time slices. [See all results, counts, and caveats](docs/multiseed-results.md).

These results are exploratory: the test window was previously inspected, labels cover only a subset, the feature semantics are incomplete, and snapshots are retrospective. A conservative set of 20 numeric features excludes publisher-identified future-leaking ranges, but this does not establish real-time availability. The models are different families, so this is not a causal test of graph features. Cryptocurrency transactions are not PayPal payments, and no operational performance is established. An independent holdout and evaluation of the evidence workflow remain future work.

## Reproduce on Kaggle

1. Import [notebooks/kaggle_research.ipynb](notebooks/kaggle_research.ipynb) into a Kaggle notebook.
2. Attach the original Elliptic dataset using **Add Input**, review its terms, and enable notebook internet for the repository clone.
3. Run the notebook cells. It checks out the recorded experiment revision `bc134423bc5baf84440aa7249a7b8cbaec13510d` and runs the fixed three-seed comparison. The output includes pooled and per-time-step metrics in `/kaggle/working/risktrace-results`.
4. Save a Kaggle version or download permitted outputs if you need them after the session. Runtime and numerical results can vary with the environment; the recorded run's versions and aggregate results are in the research report. The repository does not redistribute the dataset or row-level predictions.

The Python pipeline provides dataset audit, temporal tabular baselines, GraphSAGE, per-window evaluation, and a separate bounded graph-retrieval module. Preprocessing is fitted on labeled training nodes; unknown labels are excluded from supervised loss and metrics but may participate in graph message passing. See the notebook and research report for the exact protocol and data-availability limitations.

The [independent evaluation plan](docs/next-evaluation.md) explains why a fresh compatible holdout and real participant study remain open, and how to run the experimental local-model prototype against a label-free SQLite store. Scripted unit tests verify its control flow; they are not a model benchmark.

## Run and test locally

Open `index.html` in a modern browser for the static demo. For Python research code, use Python 3.11+ and `pip install -e .`; obtain the dataset separately under its terms. Tests can be run with:

```bash
python -m unittest discover -s tests -v
node tests/evidence.test.cjs
```

For an internship application, describe the work as an exploratory benchmark and a synthetic evidence-review prototype. The measured results support a discussion of temporal evaluation and model tradeoffs; they do not support a claim of production fraud detection.

