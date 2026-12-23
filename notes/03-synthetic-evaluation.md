# Evaluation on synthetic graphs

14 August 2026. Scripts: `scripts/train_gcn.py`, `scripts/eval_gate2_synthetic.py`

Before using the QOBLIB graphs, the network was compared with the greedy algorithm on 50 synthetic graphs that were not used for training or
validation.

## Training

The network has 4 layers and a hidden dimension of 32. It was trained during 80 epochs with 450 graphs, and 50 were used for validation. The
training loss decreased from 0.36 to 0.15 and the validation loss from 0.19 to 0.14.

## Results

| Method | Mean size | Wins / ties / losses against greedy |
|---|---|---|
| Greedy algorithm | 21.16 | n/a |
| GCN, evaluated once | 18.88 | 1 / 13 / 36 |
| GCN, evaluated after each node | 22.18 | 29 / 17 / 4 |

First, the network was evaluated once for each graph, and the nodes were selected in the order of their probabilities. The result was worse than
the greedy algorithm.

In order to find the cause, the probabilities were studied on a graph of 91 nodes. Their correlation with the degree is -0.68. The five nodes with
the highest probability have degrees between 4 and 6, and the five with the lowest have degrees between 11 and 16. This is the expected behaviour,
so the problem was not in the training.

The difference is in the construction of the set. The greedy algorithm calculates the degrees again after each node is removed, while the order given
by the network was fixed. When a node is reached, its neighbours may have changed. Li et al. (2018) reported a similar effect: in their Table 4, the
network without a search solves 18.8% of the SATLIB validation problems, and the complete method solves 100%.

The network was then evaluated again on the remaining graph after each selected node (`iterative_decode` in `src/gcn_infer.py`). With the same
trained weights, the mean size increased to 22.18. The 50 graphs take 8.3 s.

## Training on an Apple GPU

Two trainings of 80 epochs with MPS stopped before finishing, without an error message. The process was still open, but there was no progress for more
than 30 minutes. A short test of 5 epochs had finished correctly. The cause was not found, and the CPU was used for all the results.
