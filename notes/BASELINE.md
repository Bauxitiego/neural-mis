# Milestone 2: classical greedy baseline

**Date:** 2026-08-14
**Script:** `scripts/run_baseline.py`

Min-degree greedy, no ML, run on all 50 QOBLIB instances. Full per-instance table in the
script's output; summary here.

## Result

Overall pooled mean ratio 0.919, but this number is not the point — the family-level
spread is:

| Family | Instances | Mean ratio | Min ratio |
|---|---|---|---|
| MANN | 1 | 0.667 | 0.667 |
| brock | 6 | 0.865 | 0.739 |
| frb (BHOSLIB) | 5 | 0.817 | 0.778 |
| C (DIMACS random) | 3 | 0.867 | 0.778 |
| p_hat (geometric) | 2 | 0.869 | 0.833 |
| gen (DIMACS generated) | 1 | 0.841 | 0.841 |
| johnson, hamming6-*, c-fat, insecta, real-world (misc/other) | 15 | 0.95-1.00 | 0.89-1.00 |

Greedy is weakest on exactly the families the DIMACS/BHOSLIB literature built to be hard
for simple heuristics (`brock`, `frb`) and on `MANN-a9` (a Steiner-triple-system graph
with very few, hard-to-find independent vertices). It's at or near 1.0 on algebraically
regular graphs (Johnson, Hamming) and small real-world networks. That's the expected
shape for a correct greedy implementation, not a sign of a bug.

## Runtime

6.5s total across all 50 instances, including 3.43s for C4000-5 (4000 nodes, ~4M edges,
the largest and densest instance). Fast enough that the classical baseline is not the
bottleneck anywhere in this project.

## What this sets up

The GCN's job is to close the gap on `brock`, `frb`, and `MANN` specifically — the
families where greedy already does well have little room to show improvement, and a
result reported only as one pooled number would hide exactly where a learned model
would or wouldn't be earning its keep.
