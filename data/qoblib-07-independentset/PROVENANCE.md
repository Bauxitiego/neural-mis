Source: https://github.com/ZIB-AOPT/QOBLIB, problem class `07-independentset`.
Pinned commit: `f0d8095d71e8b22fb89b9803fbd62e4b31505c3e`, fetched 2026-08-14.
Data license: CC BY 4.0 (`LICENSE.data` in the source repo). Code (the `check/` tool, not
copied here) is Apache 2.0.

QOBLIB is built by the Quantum Optimization Working Group (IBM Quantum, ZIB, Purdue and
others), initiated July 2023, to benchmark quantum optimization methods against instances
"difficult for existing classical algorithms and can (mostly) be linked to
practically-relevant applications."

Most named instances (`brock*`, `C500-9`, `C4000-5`, `keller4`, `keller6`, `hamming10-4`,
`gen200_p0-9_44`, `p_hat1500-1`, `p_hat1500-3`) are DIMACS/BHOSLIB max-clique benchmark
graphs, deliberately inverted by QOBLIB so independent-set results on them are directly
comparable to the published max-clique literature on the same graphs (see the source repo's
`instances/README.md`). This is what makes Li, Chen & Koltun (2018), "Combinatorial
Optimization with Graph Convolutional Networks and Guided Tree Search," a usable validation
target: their Table 2 reports results on this same instance family.

46 named instances (50 files each in instances/ and solutions/ including a README, now
removed from the local copy). Most solutions are `.opt.sol` (proven optimal); a handful are
`.bst.sol` (best known, not proven optimal) — see the filenames themselves for which.
