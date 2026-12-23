---
license: apache-2.0
tags:
  - graph-neural-network
  - combinatorial-optimization
  - maximum-independent-set
  - pytorch-geometric
  - quantum-optimization
datasets:
  - ZIB-AOPT/QOBLIB
---

# Neural Maximum Independent Set

This model is a graph convolutional network with 4 layers and a hidden dimension of 32. It was trained with
synthetic random graphs in order to build large independent sets. The evaluation uses the 50 Maximum
Independent Set graphs of [QOBLIB](https://github.com/ZIB-AOPT/QOBLIB), a benchmark for quantum optimisation
methods made by IBM Quantum, ZIB and Purdue. The code and the complete results are on
[GitHub](https://github.com/Bauxitiego/neural-mis).

## Results

Compared with a classical greedy algorithm, the model found a larger set on 21 graphs, the same size on 25 and
a smaller one on 4. The improvement is larger in the families where the greedy algorithm was further from the
best known value. On the two keller graphs the result is much worse, with a decrease between 0.29 and 0.36 in
the size of the set divided by the best known size. The reason is not known. The values for each family are in
[`notes/04-qoblib-evaluation.md`](https://github.com/Bauxitiego/neural-mis/blob/main/notes/04-qoblib-evaluation.md).

The use of this type of network for the problem was proposed by Li, Chen and Koltun (2018).

## Usage

The file contains only the weights. The architecture is in [`src/model.py`](https://github.com/Bauxitiego/neural-mis/blob/main/src/model.py).

```python
import torch
from model import MISNet  # from github.com/Bauxitiego/neural-mis, src/model.py

model = MISNet(hidden_dim=32, n_layers=4)
model.load_state_dict(torch.load("gcn.pt", map_location="cpu"))
model.eval()
```

The set should be built with `gcn_infer.iterative_decode(model, graph)`, which evaluates the network again
after each selected node. Using the probabilities only once gives a worse result than the greedy algorithm.

## Training data

The model was trained with 500 synthetic Erdos-Renyi graphs of 20 to 2,000 nodes and densities from 0.05 to
0.5. The labels were obtained with a randomised greedy algorithm followed by local search, with 20 restarts for
each graph. The graphs are published in
[Bauxitiego/neural-mis-training-graphs](https://huggingface.co/datasets/Bauxitiego/neural-mis-training-graphs).

## License

The code and the weights are under the Apache 2.0 license. The QOBLIB data used in the evaluation is under
CC BY 4.0, and its attribution is in `data/qoblib-07-independentset/PROVENANCE.md` in the GitHub repository.
