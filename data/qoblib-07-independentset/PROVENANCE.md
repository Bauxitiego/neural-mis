# Source of the data

- Source: https://github.com/ZIB-AOPT/QOBLIB, problem class `07-independentset`
- Commit: `f0d8095d71e8b22fb89b9803fbd62e4b31505c3e`, downloaded on 14 August 2026
- License of the data: CC BY 4.0 (`LICENSE.data` in the source repository)

QOBLIB was created by the Quantum Optimization Working Group, with members from IBM Quantum, ZIB, Purdue and other institutions. Its purpose is to compare
quantum optimisation methods on problems that are difficult for classical algorithms.

There are 50 graphs and 50 solutions. The solutions with the extension `.opt.sol` (38) are proven to be optimal, and the ones with `.bst.sol` (12) are the
best known.

Several graphs, such as `brock*`, `C500-9`, `C4000-5`, `keller4`, `keller6`, `hamming10-4`, `gen200_p0-9_44` and `p_hat1500-*`, come from the DIMACS and BHOSLIB
benchmarks for the maximum clique problem. QOBLIB uses the complement of those graphs. An independent set in the complement is a clique in the original graph,
so the results can be compared with the published ones for that problem.
