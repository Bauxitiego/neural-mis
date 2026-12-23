# Neural Maximum Independent Set

Given a graph, the Maximum Independent Set problem consists in finding the largest group of nodes
where no two nodes are connected. In this project a graph convolutional network (GCN) was trained
to build these sets, and it was compared with a classical greedy algorithm. The evaluation uses the
50 Maximum Independent Set graphs of [QOBLIB](https://github.com/ZIB-AOPT/QOBLIB), a benchmark for
quantum optimisation methods made by IBM Quantum, ZIB and Purdue. The optimal solution is known for
38 of the graphs. For the other 12, the best known value is used.

## Results

The GCN found a larger set than the greedy algorithm on 21 of the 50 graphs, the same size on 25
and a smaller one on 4. The table shows the mean size of the set divided by the best known size,
for the families with the largest differences.

| Family | Graphs | Greedy | GCN | Wins / ties / losses |
|---|---|---|---|---|
| frb (BHOSLIB) | 5 | 0.817 | 0.872 | 4 / 1 / 0 |
| C (DIMACS) | 3 | 0.867 | 0.933 | 3 / 0 / 0 |
| R (random) | 2 | 0.910 | 0.958 | 2 / 0 / 0 |
| brock | 6 | 0.865 | 0.861 | 1 / 4 / 1 |
| hamming | 3 | 0.967 | 0.933 | 0 / 2 / 1 |
| keller | 2 | 0.907 | 0.581 | 0 / 0 / 2 |

The improvement is larger in the families where the greedy algorithm was further from the best
known value. On the two keller graphs the GCN is much worse. In order to correct this, the network
was trained again with small-world graphs added to the training data. The result on the keller
graphs did not change, and the total was 23 wins, 22 ties and 5 losses. The first model is the one
reported here. See [`notes/04-qoblib-evaluation.md`](notes/04-qoblib-evaluation.md) and
[`notes/05-keller-graphs.md`](notes/05-keller-graphs.md).

## Method

The network was trained with 500 synthetic random graphs. The labels were obtained with a randomised
greedy algorithm followed by local search. No QOBLIB graph was used for training.

At first, the nodes were ordered once with the output of the network and the set was built in that
order. On 50 synthetic test graphs this was worse than the greedy algorithm in 36 cases. After that,
the network was run again on the remaining graph each time a node was selected. With the same trained
model, the result on those graphs was 29 wins, 17 ties and 4 losses.

The use of a GCN for this problem was proposed by Li, Chen and Koltun (2018). This repository does
not propose a new method. An earlier version of [`SPEC.md`](SPEC.md) said that their paper used some
of the same graphs as QOBLIB. That is incorrect, and the correction is in the file.

## Limitations

Several families have only two or three graphs. The reason for the keller result is still not known.

## How to run it

```bash
python3.12 -m venv .venv && ./.venv/bin/pip install -r requirements.txt

./scripts/fetch_qoblib_data.sh              # pinned QOBLIB instances, ~87MB
./.venv/bin/python scripts/verify_data.py   # check the data

./.venv/bin/python scripts/run_baseline.py  # classical greedy baseline, all 50 instances

./.venv/bin/python scripts/generate_training_data.py \
    --n-graphs 500 --restarts 20 --out-dir data/synthetic_train
./.venv/bin/python scripts/train_gcn.py --epochs 80 --device cpu \
    --hidden-dim 32 --n-layers 4 --out checkpoints/gcn.pt

./.venv/bin/python scripts/eval_gate2_synthetic.py --checkpoint checkpoints/gcn.pt
./.venv/bin/python scripts/eval_gate1_qoblib.py --checkpoint checkpoints/gcn.pt
```

Training on an Apple GPU (`--device mps`) stopped without an error in two attempts. The CPU is slower
but it completed the training. More details are in `notes/03-synthetic-evaluation.md`.

## Repository

| Folder | Content |
|---|---|
| `src/` | Data loader, greedy algorithm, labels, synthetic graphs, network and decoding |
| `scripts/` | One script for each step |
| `notes/` | Results of each experiment |

The [model](https://huggingface.co/Bauxitiego/neural-mis) and the
[training graphs](https://huggingface.co/datasets/Bauxitiego/neural-mis-training-graphs) are on
Hugging Face.

## License

The code is under Apache 2.0. The QOBLIB graphs are under CC BY 4.0, and their source is described in
`data/qoblib-07-independentset/PROVENANCE.md`.
