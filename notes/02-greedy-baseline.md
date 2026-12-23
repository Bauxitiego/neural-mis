# Greedy algorithm on QOBLIB

14 August 2026. Script: `scripts/run_baseline.py`

The greedy algorithm selects the node with the lowest degree, removes its neighbours and repeats the process. It was applied to the 50 graphs
of QOBLIB. The ratio is the size of the set divided by the best known size.

## Results

The mean ratio of the 50 graphs is 0.919. The following table shows some of the families.

| Family | Graphs | Mean ratio | Minimum ratio |
|---|---|---|---|
| MANN | 1 | 0.667 | 0.667 |
| frb (BHOSLIB) | 5 | 0.817 | 0.778 |
| gen (DIMACS) | 1 | 0.841 | 0.841 |
| brock | 6 | 0.865 | 0.739 |
| C (DIMACS) | 3 | 0.867 | 0.778 |
| p_hat (geometric) | 2 | 0.869 | 0.833 |

The lowest values are in the families `MANN`, `frb` and `brock`. The graphs of `frb` and `brock` were designed to be difficult for simple
algorithms. In the Johnson graphs, most of the Hamming graphs and the small networks from real data, the ratio is close to 1.0. In those
families a different method can only give a small improvement.

The 50 graphs take 6.5 s in total. The largest one, C4000-5, takes 3.43 s.
