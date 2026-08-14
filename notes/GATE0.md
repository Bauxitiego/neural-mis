# Gate 0: QOBLIB data checks out

**Date:** 2026-08-14
**Script:** `scripts/verify_data.py`
**Result:** PASS

## What this checks

Before building anything on QOBLIB's Maximum Independent Set data: does every provided
solution actually verify as a genuine independent set, and does its size match its own
claimed objective value where one is stated. Not a formality — a claimed solution that
turns out invalid would silently poison every downstream comparison.

## Result

50 instances (46 named graphs; a few carry both an `.opt.sol` and were counted once by
whichever file existed). 38 proven optimal, 12 best-known (not proven optimal). Node
counts from 17 (farm) to 4,000 (C4000-5). Every single one: the provided node set is
genuinely independent (no two chosen nodes share an edge), and where an objective value
is stated in the solution file's header, it matches the actual set size exactly.

A subset of `.bst.sol` files (C4000-5, C500-9, R_500/1000, brock400-1, brock800-1,
frb45-21-3, frb50-23-3, frb59-26-2, hamming10-4, p_hat1500-1/3, socfb-*, sorrell4) have
no "Objective value" header at all, just the bare node list — the checker reports these
as `n/a` for claimed size rather than failing them, since there's nothing to compare
against; independence was still confirmed for every one.

Two instance files (`C4000-5.gph` and eight others) came back empty on first fetch:
GitHub's Contents API silently truncates files over roughly 1MB rather than erroring.
Re-fetched via `raw.githubusercontent.com` instead, pinned to the same commit. Worth
remembering for any future QOBLIB pull — the Contents API is not reliable for the larger
instances in this dataset.

## Conclusion

The data is trustworthy. Every downstream comparison (approximation ratio, baseline gap,
Gate 1's literature comparison) can treat these solutions as real ground truth. Next:
Milestone 2, the classical greedy baseline across all 50 instances.
