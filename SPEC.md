# Neural Maximum Independent Set: design

Diego F. Martínez-Valencia, 14 August 2026

## Purpose

The purpose of this project is to train a graph convolutional network (GCN) with synthetic graphs and to evaluate it on benchmark
graphs that were not used for training. The task is the Maximum Independent Set problem: to find the largest group of nodes where no
two nodes are connected.

This problem was selected from the ten classes of QOBLIB because it is simple to define and to verify. The input is a graph, the output
is a group of nodes, and there is only one constraint. There is also previous work on neural methods for it.

## Previous work

The method follows Li, Chen and Koltun (2018), "Combinatorial Optimization with Graph Convolutional Networks and Guided Tree Search".
The contribution of this repository is the evaluation on QOBLIB for each family of graphs.

**Correction, 14 August 2026.** The first version of this document said that the results of that paper included some of the graphs of
QOBLIB, and it planned to reproduce them. This was incorrect. The paper uses SATLIB, SAT Competition 2017, BUAA-MC, SNAP social networks
and citation networks. For this reason, the results are compared with the solutions provided by QOBLIB.

## Data

**Evaluation.** The 50 graphs of the problem class `07-independentset` of QOBLIB, taken from a fixed commit (see
[`PROVENANCE.md`](data/qoblib-07-independentset/PROVENANCE.md)). They have between 17 and 4,000 nodes. The optimal solution is known for
38 of them, and the best known solution is given for the other 12. The graphs belong to different families: random, algebraic (Hamming,
Johnson, keller), geometric (p_hat) and networks from real data.

**Training.** Random Erdos-Renyi graphs, with sizes and densities similar to the evaluation set. Several families of QOBLIB have a
structure that is very different from these graphs. The results can therefore be worse in those families, and they have to be reported
separately.

**Labels.** Two options were considered: supervised learning with solutions from a search algorithm, and reinforcement learning with the
size of the set as the reward. The first one was selected because it is simpler to train and is closer to the method of Li et al.

## Methods compared

1. **Greedy algorithm.** The node with the lowest degree is selected, its neighbours are removed, and the process is repeated. This is the
   baseline.
2. **GCN, evaluated once.** The network gives a probability for each node, and the set is built in the order of the probabilities.
3. **GCN, evaluated after each node.** The network is evaluated again on the remaining graph each time a node is selected.

The second method was worse than the greedy algorithm on synthetic graphs, and it was replaced by the third one. A tree search, as in Li et
al., was considered as a possible extension and was not implemented.

## Evaluation

The measure is the size of the set divided by the size of the best known solution. It is calculated for each graph and then for each
family. For the 12 graphs without a proven optimum, the real ratio could be lower.

| Step | File |
|---|---|
| Verification of the QOBLIB solutions | [`notes/01-data-check.md`](notes/01-data-check.md) |
| Greedy algorithm on the 50 graphs | [`notes/02-greedy-baseline.md`](notes/02-greedy-baseline.md) |
| GCN on synthetic graphs that were not used for training | [`notes/03-synthetic-evaluation.md`](notes/03-synthetic-evaluation.md) |
| GCN on the 50 graphs | [`notes/04-qoblib-evaluation.md`](notes/04-qoblib-evaluation.md) |
| Study of the keller graphs | [`notes/05-keller-graphs.md`](notes/05-keller-graphs.md) |
