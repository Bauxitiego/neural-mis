# Neural Maximum Independent Set

A graph convolutional network trained entirely on free synthetic data, evaluated
against [QOBLIB](https://github.com/ZIB-AOPT/QOBLIB)'s Maximum Independent Set
benchmark — 50 real graphs, 38 with proven-optimal solutions, 12 with documented
best-known values. QOBLIB was built by IBM Quantum, ZIB, and Purdue to benchmark
quantum optimization methods; this uses classical deep learning on the same problem
instead. See [`SPEC.md`](SPEC.md) for the full honest-novelty statement, gates, and
design decisions, and [`notes/`](notes/) for the actual results and two negative
findings along the way.

## Result, stated plainly

**Beats a classical greedy baseline on 23 of 50 instances, ties on 22, loses on 5** —
concentrated, not evenly spread. Wins are real and land where the baseline was weakest
(`frb`/BHOSLIB: 5 wins, 0 losses; `C`-family: 3/3 wins). One family, `keller`, fails
badly (an 0.29-0.36 drop in solution quality) despite two independent, documented
attempts to fix it. See [`notes/GATE1.md`](notes/GATE1.md) for the full per-family
breakdown and [`notes/KELLER_FIX_ATTEMPT.md`](notes/KELLER_FIX_ATTEMPT.md) for what was
tried and ruled out.

This is not "the GCN beats greedy." That framing is true on the pooled number and false
in spirit. The honest claim is narrower and more specific, and the per-family reporting
throughout this repo is built to keep it that way rather than average it into one
misleading headline.

## What this proves, and what it doesn't

GNN-guided construction heuristics for Maximum Independent Set are established
technique, most directly from Li, Chen & Koltun (2018), "Combinatorial Optimization
with Graph Convolutional Networks and Guided Tree Search." This isn't a new method.
What's here: an honest, reproducible evaluation on a specific, credible, quantum-
optimization-relevant benchmark, with training data generated for free and never
touching the evaluation set, validated against QOBLIB's own exact ground truth rather
than a literature comparison that turned out not to apply (see `SPEC.md`'s correction
note — an earlier draft of this spec claimed a shared-instance comparison with the Li et
al. paper that didn't hold up once actually checked against the source).

## Reproduce it

```bash
python3.12 -m venv .venv && ./.venv/bin/pip install -r requirements.txt

./scripts/fetch_qoblib_data.sh              # pinned QOBLIB instances, ~87MB
./.venv/bin/python scripts/verify_data.py   # Gate 0: data integrity

./.venv/bin/python scripts/run_baseline.py  # classical greedy baseline, all 50 instances

./.venv/bin/python scripts/generate_training_data.py \
    --n-graphs 500 --restarts 20 --out-dir data/synthetic_train
./.venv/bin/python scripts/train_gcn.py --epochs 80 --device cpu \
    --hidden-dim 32 --n-layers 4 --out checkpoints/gcn.pt

./.venv/bin/python scripts/eval_gate2_synthetic.py --checkpoint checkpoints/gcn.pt
./.venv/bin/python scripts/eval_gate1_qoblib.py --checkpoint checkpoints/gcn.pt
```

Trained model and training dataset also published on Hugging Face:
[Bauxitiego/neural-mis](https://huggingface.co/Bauxitiego/neural-mis) (model) and
[Bauxitiego/neural-mis-training-graphs](https://huggingface.co/datasets/Bauxitiego/neural-mis-training-graphs)
(dataset).

Use `--device mps` at your own risk — it stalled twice in this project's own training
runs (uninterruptible-sleep hang partway through, no crash, no error, just stopped
making progress); see `notes/GATE2.md`. CPU training is slower per epoch but reliable.

## Repo layout

- `SPEC.md` — the spec, written before any model, including its own correction note
- `src/` — DIMACS loader, classical baseline, local-search labeling, synthetic graph
  generation, GCN model, decoding (both the static version that failed Gate 2 and the
  iterative one that fixed it, kept side by side rather than deleting the failure)
- `scripts/` — one script per pipeline stage, each independently re-runnable
- `notes/` — dated, append-only findings: `GATE0.md` through `GATE2.md`,
  `BASELINE.md`, `KELLER_FIX_ATTEMPT.md`

## License

Code: Apache 2.0. QOBLIB instance data: CC BY 4.0 (see
`data/qoblib-07-independentset/PROVENANCE.md` for attribution and the pinned source
commit).
