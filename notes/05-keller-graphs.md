# Study of the keller graphs

14 August 2026. Checkpoint: `checkpoints/gcn_v2.pt`, trained with `data/synthetic_train_v2/`

The GCN has a much lower result than the greedy algorithm on the two keller graphs (see
[`04-qoblib-evaluation.md`](04-qoblib-evaluation.md)). Two possible causes were studied.

## Regularity of the degrees

The nodes of the keller graphs have similar degrees. The coefficient of variation is 0.12 for keller4 and 0.09 for keller6. However, it is 0.04 for
brock200-1 and 0.14 for C500-9, and the network does not have this problem on those graphs. The regularity does not explain the result.

## Clustering

The clustering coefficient of keller4 is 0.44, while a random graph with the same density would have 0.35. The graph frb45-21-3 also has a higher value
than expected (0.23 and 0.13), and the network improves on the greedy algorithm there. The evidence was therefore not clear, and an experiment was
made.

A new training set of 500 graphs was generated, where 30% are Watts-Strogatz graphs. These graphs have more clustering than Erdos-Renyi graphs. The
network was trained again with the same architecture and parameters.

| | Original model | New model |
|---|---|---|
| keller4 | 0.636 | 0.636 |
| keller6 | 0.525 | 0.525 |
| p_hat1500-1 | 0.833 | 0.750 |
| 50 QOBLIB graphs (wins / ties / losses) | 21 / 25 / 4 | 23 / 22 / 5 |
| Mean size on synthetic graphs | 22.18 | 22.08 |

The result on the keller graphs did not change, and there is a new loss on p_hat1500-1. The new model has two more wins and one more loss in total.

## Conclusion

Adding graphs with more clustering did not correct the problem. Both models give sets of exactly the same size on the keller graphs, although they were
trained with different data. A possible explanation is that the selection depends mainly on the degree of the nodes in these graphs. This was not
verified.

The original model was kept, and the result on the keller graphs is reported as a limitation.
