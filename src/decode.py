"""Turn per-node probabilities into a valid independent set.

One-shot greedy: sort all nodes by predicted probability, walk the list, add a node if
none of its neighbours are already chosen. No re-inference on the shrinking graph (that
variant is the guided-tree-search extension, SPEC.md milestone 7, not this one).
"""

import networkx as nx
import numpy as np


def greedy_decode(g, node_order, probs):
    """node_order: list of node ids matching probs' index order."""
    order = sorted(range(len(node_order)), key=lambda i: -probs[i])
    chosen = set()
    blocked = set()
    for i in order:
        node = node_order[i]
        if node in blocked:
            continue
        chosen.add(node)
        blocked.update(g.neighbors(node))
    return chosen
