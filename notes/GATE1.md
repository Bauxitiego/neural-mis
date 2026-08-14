# Gate 1: GCN beats classical greedy on QOBLIB, with an honest, real weak spot

**Date:** 2026-08-14
**Script:** `scripts/eval_gate1_qoblib.py`
**Result:** PASS (directionally) — 21 wins, 25 ties, 4 losses out of 50 instances

## Result

Overall counts pass the gate's own bar (more wins than losses, on a real fraction of
instances), but the pooled number hides more than it shows. Per family:

| Family | Instances | Greedy mean | GCN mean | Wins | Ties | Losses |
|---|---|---|---|---|---|---|
| frb (BHOSLIB) | 5 | 0.817 | **0.872** | 4 | 1 | 0 |
| C (DIMACS random) | 3 | 0.867 | **0.933** | 3 | 0 | 0 |
| R (thesis-generated random) | 2 | 0.910 | **0.958** | 2 | 0 | 0 |
| socfb, sorrell, gen, p_hat, sloane | 12 | 0.85-0.96 | higher, all | wins/ties | — | 0 |
| **keller** | 2 | 0.907 | **0.581** | 0 | 0 | **2** |
| hamming | 3 | 0.967 | 0.933 | 0 | 2 | 1 |
| brock | 6 | 0.865 | 0.861 | 1 | 4 | 1 |
| johnson, insecta, c-fat, real-world (misc/other) | 14 | ~0.98-1.00 | same or better | — | mostly ties | 0 |

**The wins are real and concentrated exactly where they should be:** `frb` and `C` are
where classical greedy struggled most in the baseline (notes/BASELINE.md), and that's
where the GCN closes the most ground. That's the model doing something greedy's
degree-only heuristic can't.

**The keller loss is real and substantial, not noise.** keller4 went from 1.000 (greedy
already optimal) to 0.636. keller6 went from 0.814 to 0.525. Both losses, both large.

## Why keller specifically

Keller graphs are constructed from Keller's conjecture on cube tilings, a highly
regular, non-random algebraic structure — nothing like the Erdős-Rényi graphs this model
trained on. This is the exact distribution-shift risk named in SPEC.md before any model
was built, now landed on a specific, identifiable family rather than staying an abstract
worry. Notably, the *other* structured families named as risky in advance (Hamming,
Johnson) held up fine — one hamming loss, otherwise ties — so the risk was correctly
anticipated in kind but not perfectly in which specific family would be hit hardest.

## What this means for the honest writeup

Not "the GCN beats greedy." That framing would be true on the pooled number and false in
spirit. The accurate claim: **a GCN trained purely on synthetic random graphs
transfers well to some structured benchmark families (frb, C, thesis-random) and fails
outright on at least one (keller)**, with the rest roughly a wash because greedy was
already close to optimal there and left little room to move. That's a real, specific,
falsifiable finding — more interesting than either "it works" or "it doesn't," and
exactly what the family-level reporting requirement in SPEC.md was designed to surface.

## Next

Milestone 6 (full evaluation) is effectively done by this run. Remaining before
publish: decide whether to attempt closing the keller gap (e.g. a training-graph family
that includes some structured/algebraic graphs, not only ER) or report it as a known
limitation, per SPEC.md's definition-of-done item 5.
