---
license: apache-2.0
task_categories:
  - graph-ml
language:
  - en
tags:
  - graph-neural-network
  - combinatorial-optimization
  - maximum-independent-set
  - synthetic
pretty_name: Synthetic Maximum Independent Set training graphs
size_categories:
  - n<1K
configs:
  - config_name: default
    data_files:
      - split: train
        path: train.parquet
      - split: validation
        path: validation.parquet
---

# Synthetic Maximum Independent Set training graphs

This dataset contains 500 synthetic Erdos-Renyi graphs with 20 to 1,972 nodes and densities from 0.05 to 0.5.
It was used to train [Bauxitiego/neural-mis](https://huggingface.co/Bauxitiego/neural-mis), a graph
convolutional network for the Maximum Independent Set problem. The code and the results are on
[GitHub](https://github.com/Bauxitiego/neural-mis).

The labels were obtained with a randomised greedy algorithm followed by a (1,2)-exchange local search, with 20
restarts for each graph. They are the best sets found by this method. It was not proved that they are optimal.

The model was evaluated with the 50 graphs of [QOBLIB](https://github.com/ZIB-AOPT/QOBLIB). None of those graphs
is included here.

## Splits

The `train` split has 450 graphs and the `validation` split has 50, in the order in which they were generated.
The model was trained with a different random split of the same 500 graphs, therefore these splits do not
reproduce the original training exactly.

## Columns

| Column | Type | Description |
|---|---|---|
| `graph_id` | int | Index of the graph. The random seed was `[seed, graph_id]` |
| `n` | int | Number of nodes |
| `density_p` | float | Edge probability used to generate the graph |
| `er_seed` | int | Seed given to `networkx.erdos_renyi_graph` |
| `edge_src`, `edge_dst` | list\<int32\> | List of edges in two parallel arrays, with one direction for each edge |
| `soft_label` | list\<float32\> | For each node, fraction of the best restarts that include it. A restart is counted when its set has at most one node less than the best one |
| `hard_label` | list\<int8\> | For each node, 1 if it belongs to the best set found and 0 otherwise |
| `best_size` | int | Size of the best set found |

The model was trained with `soft_label`. A graph can have many different sets with the same size, and using only
one of them as the label would penalise the others. The column `hard_label` gives a single solution.

## Generation

The graphs can be generated again with the scripts of the GitHub repository:

```bash
python scripts/generate_training_data.py --n-graphs 500 --restarts 20 \
    --out-dir data/synthetic_train
python scripts/build_hf_dataset.py
```

## License

Apache 2.0. The data is completely synthetic.
