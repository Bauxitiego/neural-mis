"""Apply a trained GCN to a networkx graph and build an independent set.

Used by eval_qoblib.py and eval_synthetic.py.
"""

import numpy as np
import torch

from decode import greedy_decode


def graph_to_features(g):
    nodes = list(g.nodes)
    node_index = {n: i for i, n in enumerate(nodes)}
    degree = np.array([g.degree(n) for n in nodes], dtype=np.float32)
    max_deg = max(degree.max(), 1.0)
    x = np.stack([np.ones(len(nodes), dtype=np.float32), degree / max_deg], axis=1)

    edges = np.array(g.edges, dtype=np.int64)
    if len(edges) == 0:
        edge_index = np.zeros((2, 0), dtype=np.int64)
    else:
        idx = np.vectorize(node_index.get)(edges)
        edge_index = np.concatenate([idx, idx[:, ::-1]], axis=0).T
    return nodes, torch.tensor(x), torch.tensor(edge_index, dtype=torch.long)


def predict_and_decode(model, g, device="cpu"):
    """Evaluate the network once and select the nodes in the order of their probabilities.
    This was worse than the greedy algorithm (notes/03-synthetic-evaluation.md) and is kept
    for comparison.
    """
    model.eval()
    nodes, x, edge_index = graph_to_features(g)
    with torch.no_grad():
        logits = model(x.to(device), edge_index.to(device))
        probs = torch.sigmoid(logits).cpu().numpy()
    return greedy_decode(g, nodes, probs)


def iterative_decode(model, g, device="cpu"):
    """Evaluate the network again on the remaining graph after each selected node."""
    model.eval()
    remaining = g.copy()
    chosen = set()
    while remaining.number_of_nodes() > 0:
        nodes, x, edge_index = graph_to_features(remaining)
        with torch.no_grad():
            logits = model(x.to(device), edge_index.to(device))
            probs = torch.sigmoid(logits).cpu().numpy()
        best = nodes[int(np.argmax(probs))]
        chosen.add(best)
        remaining.remove_nodes_from([best, *remaining.neighbors(best)])
    return chosen
