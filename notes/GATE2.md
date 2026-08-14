# Gate 2: static decode fails, iterative re-inference fixes it

**Date:** 2026-08-14
**Scripts:** `scripts/train_gcn.py`, `scripts/eval_gate2_synthetic.py`
**Result:** FAIL (static decode), then **PASS** (iterative decode, same trained model)

## Update: fixed

Re-ran with `iterative_decode` (`src/gcn_infer.py`): re-run the GCN forward pass on the
residual graph after every pick instead of committing to one static ranking. Same
trained model, no retraining needed — this was purely a decode-time problem, not a
model-quality problem, exactly as the diagnosis below concluded.

50 held-out synthetic graphs: mean greedy 21.16, **mean GCN 22.18**, 29 wins / 17 ties /
4 losses. A real margin, not noise, and directionally consistent with Li et al.'s own
finding that raw GCN output needs iterative refinement to be competitive (see below).

Runtime: 8.3s for 50 graphs, cheap enough that iterative decode's extra forward passes
are not a practical concern at this scale. Revisit if QOBLIB's largest instances
(C4000-5, 4000 nodes) turn out to need many more picks per graph than these synthetic
ones do.

**Gate 1 (QOBLIB) is next, now that this is unblocked.**

---

Original failure analysis, kept for the record rather than deleted:

## Training

80 epochs, CPU (MPS failed twice, see below), 4-layer GCN, hidden dim 32, 450 training
graphs / 50 validation graphs from the synthetic corpus. Converged cleanly: train loss
0.36 to 0.15, val loss 0.19 to 0.14, no overfitting, still slightly improving at epoch
80. Nothing wrong with training itself.

## Gate 2 result

50 held-out synthetic graphs (fresh seed, never in training or validation):

- Mean greedy size: 21.16
- Mean GCN + one-shot greedy decode size: **18.88**
- 1 win, 13 ties, **36 losses** out of 50

Worse than the classical baseline, not just failing to beat it. Does not clear Gate 2;
per SPEC.md, no QOBLIB (Gate 1) result should be trusted until this is understood and
fixed, so Gate 1 was not run.

## Diagnosis

Checked whether the model's predictions are themselves sensible before suspecting decode
logic. On a held-out 91-node graph: probability-degree correlation -0.68, the five
highest-probability nodes have degree 4-6, the five lowest have degree 11-16, against a
graph degree range of 4-16. That is the correct direction and a believable spread (not
collapsed to a near-constant probability). The learned probabilities are not the problem.

**The decode is.** `decode.greedy_decode` ranks all nodes once from the *original*
graph's predicted probabilities, then constructs greedily against that fixed order.
`baseline.greedy_mis` recomputes degree after every removal, so its notion of "best next
node" adapts as the graph shrinks. A static ranking, however good at t=0, can't track
that a node's local neighborhood has changed by the time construction reaches it. That
adaptivity is carrying real weight, not a formality.

This is not a surprise in the literature once looked at directly: Li et al. (2018)'s own
controlled ablation (their Table 4, SATLIB validation set) reports their "Basic" method
— GCN prediction alone, no tree search — solving only 18.8% of instances, versus 100%
for the full pipeline with tree search and local search. Raw GCN output without
iterative refinement is documented to be weak in this exact literature. I had scoped the
iterative guided-tree-search variant (SPEC.md milestone 7) as optional, contingent on
the static decode "reproducing cleanly." It didn't, and this is mechanistically why.

## Conclusion and revised plan

Milestone 7 (guided tree search / iterative reduction: pick top node, remove it and its
neighbours, re-run inference on the reduced graph, repeat) is no longer optional. It's
the fix for what Gate 2 just found, not a nice-to-have extension. Re-running Gate 2 with
that decode before touching QOBLIB at all.

## Unrelated but worth recording: MPS failed twice

Both full-length MPS training attempts (80 epochs) stalled partway through — process
went to macOS's uninterruptible-sleep state, CPU usage climbing then collapsing toward
zero, no forward progress for 30+ minutes despite a short 5-epoch MPS probe run
completing cleanly beforehand. Reproduced once, not a fluke. CPU training with the same
model is slower per epoch but reliable; used CPU throughout once this became clear. If
MPS is worth revisiting later, it needs proper instrumentation from the start (this
project's first MPS attempt had none, which cost real time misdiagnosing a working-but-
slow CPU run as possibly broken).
