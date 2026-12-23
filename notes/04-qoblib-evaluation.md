# Evaluation on QOBLIB

14 August 2026. Script: `scripts/eval_gate1_qoblib.py`

The GCN was evaluated on the 50 graphs of QOBLIB and compared with the greedy algorithm. The set is built by evaluating the network again after each
selected node. The ratio is the size of the set divided by the best known size. None of these graphs was used for training.

## Results

The GCN found a larger set on 21 graphs, the same size on 25 and a smaller one on 4.

| Family | Graphs | Greedy | GCN | Wins | Ties | Losses |
|---|---|---|---|---|---|---|
| frb (BHOSLIB) | 5 | 0.817 | 0.872 | 4 | 1 | 0 |
| C (DIMACS) | 3 | 0.867 | 0.933 | 3 | 0 | 0 |
| R (random) | 2 | 0.910 | 0.958 | 2 | 0 | 0 |
| gen (DIMACS) | 1 | 0.841 | 0.909 | 1 | 0 | 0 |
| socfb | 2 | 0.936 | 0.981 | 2 | 0 | 0 |
| sorrell | 2 | 0.887 | 0.931 | 2 | 0 | 0 |
| p_hat (geometric) | 2 | 0.869 | 0.906 | 1 | 1 | 0 |
| sloane | 4 | 0.957 | 0.972 | 1 | 3 | 0 |
| es60fst (Steiner) | 4 | 0.990 | 1.000 | 2 | 2 | 0 |
| Small real networks | 7 | 0.983 | 1.000 | 2 | 5 | 0 |
| johnson | 3 | 1.000 | 1.000 | 0 | 3 | 0 |
| insecta | 2 | 1.000 | 1.000 | 0 | 2 | 0 |
| c-fat | 1 | 1.000 | 1.000 | 0 | 1 | 0 |
| MANN | 1 | 0.667 | 0.667 | 0 | 1 | 0 |
| brock | 6 | 0.865 | 0.861 | 1 | 4 | 1 |
| hamming | 3 | 0.967 | 0.933 | 0 | 2 | 1 |
| keller | 2 | 0.907 | 0.581 | 0 | 0 | 2 |

The improvement is clear in the families `frb`, `C` and `R`, where the greedy algorithm is not close to the best known value. In several of the other
families the greedy algorithm is already close to it, and most of the results are ties.

On the keller graphs the result is much worse. The ratio decreases from 1.000 to 0.636 on keller4, and from 0.814 to 0.525 on keller6. The other two losses
are brock200-3, from 0.889 to 0.778, and hamming10-4, from 0.900 to 0.800.

## Discussion

The keller graphs have a regular algebraic structure that is very different from the random graphs used for training. This was considered a possible problem
in the design. However, the Hamming and Johnson graphs are also regular, and they have only one loss in six graphs. The type of structure is therefore not a
complete explanation. The keller graphs were studied separately in [`05-keller-graphs.md`](05-keller-graphs.md).

Most of the families have a small number of graphs, so the mean of each family should be interpreted with care.
