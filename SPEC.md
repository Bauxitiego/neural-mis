# Neural Maximum Independent Set

Diego F. Martínez-Valencia. Spec version 1, 14 August 2026.

## What this proves, and what it does not

Stated before any model gets built.

**It proves:** that a classical GNN, trained entirely on free synthetic data, finds
independent sets close to optimal on hard, real benchmark graphs it was never trained on
— evaluated honestly against QOBLIB's own provided optimal or best-known solutions, with
no proxy metric. Every claim about performance is checkable to exact ground truth on 38
of the 50 instances, and to a documented best-known bound on the other 12.

**It does not prove a new method.** GNN-guided construction heuristics for Maximum
Independent Set are established, most directly in Li, Chen & Koltun (2018),
"Combinatorial Optimization with Graph Convolutional Networks and Guided Tree Search" —
the architecture and greedy-decode approach here follow their general method. **Correction,
14 Aug 2026:** this spec originally claimed their results table covered close to this
project's instance family (QOBLIB's DIMACS/BHOSLIB graphs). That was wrong, stated from
memory and not checked against the actual paper until partway through the build. Their
benchmarks are SATLIB, SAT Competition 2017, BUAA-MC, SNAP Social Networks, and citation
networks — no overlap with QOBLIB's instances. See Gate 1 below for how validation
actually works instead. What is potentially yours here: an honest, reproducible
evaluation on a specific credible benchmark tied to quantum optimization research, with
the training/eval split kept clean, validated against QOBLIB's own exact ground truth
rather than a literature comparison that doesn't actually apply.

## Why Maximum Independent Set and not another QOBLIB problem class

MIS has the deepest published neural-combinatorial-optimization literature of the ten
QOBLIB classes generally. It also has the cleanest problem statement: a graph in, a
subset of nodes out, one constraint (no two chosen nodes adjacent), one objective
(maximize count). No auxiliary constraints to get wrong, unlike vehicle routing or
portfolio optimization. The validation target is QOBLIB's own provided ground truth
(see Gate 1), not a matched external paper.

## Data

**Evaluation set: QOBLIB's 50 named instances, never trained on.** Pinned copy in
`data/qoblib-07-independentset/`, sourced from `ZIB-AOPT/QOBLIB` commit
`f0d8095d71e8b22fb89b9803fbd62e4b31505c3e` (see `PROVENANCE.md`). 38 proven optimal, 12
best-known. Sizes 17 to 4,000 nodes, densities from sparse (farm, 17 nodes/39 edges) to
near-complete (C4000-5, 4000 nodes/~4M edges). Several distinct graph families: random
(C-family, R-family), structured (Hamming, Johnson), geometric (p_hat), real-world
networks (karate, football, socfb-*, insecta-*, aves-*, mammalia-*). Gate 0 already
confirms every provided solution verifies (see `notes/GATE0.md`).

**Training set: synthetic, generated, not collected.** Erdős-Rényi random graphs, size
and density spread to roughly cover the evaluation set's range, each labelled during
generation. Free and unlimited, same structural property that made the QEC decoder and
inverse-design projects work: the labelling method is the open design question below,
not the graph generation itself, which costs nothing.

**Honest risk, named now rather than discovered later:** several evaluation families
(Hamming graphs, Johnson graphs, p_hat geometric graphs) are structurally nothing like
Erdős-Rényi graphs. Training only on ER and evaluating on these is a real
distribution-shift test, not a formality. Report per-family results separately, don't
average them into one number that hides this.

## Labelling the training data

Two options, and the choice matters more than it looks:

1. **Exact/near-exact labels via a solver** (e.g. an ILP formulation, tractable only for
   small training graphs) or a strong local-search heuristic for larger ones, then
   supervised training: GCN predicts per-node probability of membership in a large
   independent set.
2. **No labels, reinforcement learning** (reward = set size), avoiding the label-quality
   question entirely at the cost of RL's usual sample-efficiency and stability problems.

**Default to (1), supervised.** More tractable solo, at laptop scale, and closer to Li et
al. (2018)'s own approach than RL would be, even though Gate 1 no longer compares
directly against their published table (see above).

## Models

1. **Classical baseline, no ML.** A standard greedy construction heuristic (repeatedly
   pick the minimum-degree remaining node, remove its neighbours, repeat). The floor
   any ML result must clear to be worth reporting at all.
2. **GCN + static greedy decode.** Per-node membership probability from a single GCN
   forward pass, decoded by fixing nodes in probability order against the *original*
   graph. **Tried, failed Gate 2** (notes/GATE2.md): loses to plain greedy on 36 of 50
   held-out synthetic graphs. The learned probabilities are themselves sensible
   (correlate correctly and strongly with degree); the static, one-shot ranking is the
   problem, since it can't track how a node's neighbourhood changes as construction
   proceeds, and simple greedy's per-step degree recomputation apparently does real
   work. Kept here as the diagnosed failure case, not removed from the record.
3. **GCN + iterative re-inference decode, no longer optional.** Re-run the GCN forward
   pass on the residual graph after each pick, rather than committing to one static
   ranking — the direct fix for what (2) got wrong. Short of Li et al.'s full guided
   tree search (branching and backtracking on uncertain nodes), which is the next
   escalation only if this doesn't clear Gate 2 either.

Held at comparable training budget and reported honestly against each other, same
discipline as the other projects: the baseline is not a strawman to beat, it's the
number that makes the GNN result mean something.

## Evaluation

Every result checked against QOBLIB's provided optimal or best-known solution directly,
no proxy metric.

- **Approximation ratio.** Achieved set size divided by optimal (or best-known) size,
  per instance, and aggregated by graph family rather than a single pooled number —
  the risk section above is why family-level reporting is not optional.
- **Runtime**, per instance, since guided tree search buys quality at a real time cost
  that has to be shown, not hidden in a single accuracy number.
- **Gap to the classical greedy baseline.** If the GNN doesn't beat plain greedy on a
  family, that's a real, reportable result, not a failure to hide.
- ~~Gap to Li et al.'s published numbers~~ — removed, see the correction above. No shared
  instances exist to compare against.

## Validation gates

Blocking, in order, same spirit as the other two projects.

**Gate 0 (done, 14 Aug 2026).** Every QOBLIB solution provided verifies as a genuine
independent set of its claimed size. See `notes/GATE0.md`.

**Gate 1, revised 14 Aug 2026.** Originally scoped as reproducing Li et al. (2018)'s
published numbers on shared instances. Checked the actual paper directly and that
premise was wrong — their benchmarks are SATLIB, SAT Competition 2017, BUAA-MC, SNAP
Social Networks, and citation networks, none of which overlap with QOBLIB's DIMACS/
BHOSLIB independent-set family. That claim was made from memory earlier in this
project's planning and turned out false on inspection; corrected here rather than left
standing. Gate 1 now validates against QOBLIB's own ground truth directly, which is
stronger than an external table anyway: **the GCN + greedy decode must beat the
classical greedy baseline (notes/BASELINE.md) by a real, non-noise margin on a clear
majority of the 50 instances**, measured against the exact optimal (38 instances) or
documented best-known (12 instances) values already on hand. If it doesn't clear plain
greedy, nothing downstream about a "new" result means anything.

**Gate 2.** Confirm the synthetic training distribution actually produces a usable
model: held-out synthetic ER graphs, not QOBLIB instances, should show the GCN
outperforming greedy by a meaningful, non-noise margin. If it doesn't beat greedy on
graphs from its own training distribution, it has no chance on QOBLIB's harder,
differently-structured instances.

## Definition of done

1. Gates 0 through 2 pass
2. All 50 QOBLIB instances evaluated, approximation ratio and runtime reported per
   instance and aggregated by graph family, never pooled into one misleading number
3. Classical greedy baseline reported alongside the GNN result, not just the GNN
4. Gate 1's margin over classical greedy reported explicitly, by family, not just
   pooled — clear win, marginal, or lost on any family, stated plainly either way
5. Distribution-shift finding stated plainly: which families the ER-trained model
   generalises to and which it doesn't
6. Public repo, reproducible end to end, model (and if useful, the synthetic training
   dataset) on the Hub
7. A writeup that says plainly which parts are borrowed technique (nearly all of the
   method) and which are this project's own (the specific benchmark, the honest
   family-level evaluation, the distribution-shift finding)

## Risks

- **Distribution shift, already named above.** The single most likely source of a
  disappointing result, and worth finding out early rather than late.
- **C4000-5 and similarly large instances may be impractical on a laptop** for the tree
  search variant specifically; greedy decode should still be cheap. Profile before
  committing to running guided search on the largest instances.
- **Best-known (not proven optimal) instances cap the achievable ratio below 1.0** even
  for a perfect model, if the true optimum exceeds the recorded best-known value. Not
  likely to matter at the scale of gaps expected here, but worth remembering before
  reading too much into a sub-1.0 ratio on the 12 `.bst.sol` instances.
- **Scope creep toward the other nine QOBLIB problem classes.** One problem class, done
  properly with honest family-level reporting, beats a shallow pass at several.

## Milestones

| # | Milestone | Gate |
|---|---|---|
| 1 | Data pinned, loader, solution checker | Gate 0 |
| 2 | Classical greedy baseline on all 50 QOBLIB instances | Baseline numbers exist |
| 3 | Synthetic training data generator, labelling method chosen and implemented | — |
| 4 | GCN + greedy decode, reproduce Li et al. on shared instances | Gate 1 |
| 5 | GCN validated on held-out synthetic graphs vs. greedy | Gate 2 |
| 6 | Full evaluation on all 50 QOBLIB instances, family-level reporting | Done items 2-5 |
| 7 | Guided tree search extension (optional, if 4-6 land cleanly) | Compared like for like |
| 8 | Repo, Hub artifacts, writeup | Done items 6-7 |
