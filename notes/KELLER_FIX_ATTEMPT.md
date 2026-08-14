# Attempt to fix the keller regression: negative result

**Date:** 2026-08-14
**Checkpoint:** `checkpoints/gcn_v2.pt`, trained on `data/synthetic_train_v2/`

## Hypothesis

Gate 1 (notes/GATE1.md) found the GCN loses substantially on keller4/keller6 while
winning or tying almost everywhere else. Checked two candidate explanations against the
actual QOBLIB instances:

1. **Degree regularity.** Disproven directly: keller4/keller6's degree coefficient of
   variation (0.12, 0.09) is not meaningfully different from brock200-1 (0.04) or
   C500-9 (0.14), both of which the model handles fine or well.
2. **Excess clustering.** Keller graphs do show real excess clustering versus an
   Erdos-Renyi graph at the same density (keller4: 0.44 observed vs 0.35 ER-expected).
   But `frb45-21-3` shows *more* excess clustering (0.23 vs 0.13) and the model wins
   there. Not a clean explanation either, but plausible enough to test.

## Experiment

Added Watts-Strogatz small-world graphs to the training corpus (30% of graphs, real
excess clustering by construction, unlike ER) — `src/synthetic.py:sample_small_world_graph`.
Regenerated a full 500-graph corpus, retrained from scratch with identical architecture
and hyperparameters, re-ran both gates.

## Result: no effect on keller, new regression elsewhere

- keller4: 0.636 (unchanged to three decimal places)
- keller6: 0.525 (unchanged to three decimal places)
- p_hat1500-1: 0.833 -> 0.750, a new loss not present in the original model
- Overall: 23 wins / 22 ties / 5 losses, versus the original 21 / 25 / 4 -- not better

Gate 2 (held-out ER) still passes comparably (22.08 vs the original 22.18 mean), so the
diversification didn't break general performance. It specifically failed to move keller
at all.

## What the identical numbers actually mean

Two independently trained models, on genuinely different training corpora, producing
*exactly* the same decoded set size on keller4 and keller6 is itself informative: it
suggests degree is dominating the argmax-based iterative decode strongly enough on these
specific graphs that retraining on a more diverse distribution didn't change which node
gets picked first at each step. The clustering hypothesis is now disproven by direct
experiment, not just weakly supported before. The real explanation is likely more
specific to keller's exact algebraic construction than "clustering" was standing in for,
and isn't diagnosed yet.

## Recommendation

Two attempts (diagnosis-driven and empirical) have not moved this. Continuing to guess
at structural fixes without a sharper diagnosis is not a good use of further compute.
Report keller as a stated, honestly-investigated limitation (two ruled-out hypotheses
documented, not zero effort) rather than keep iterating blind. The original checkpoint
(`checkpoints/gcn.pt`) remains the one to publish, since v2 is not an improvement.
