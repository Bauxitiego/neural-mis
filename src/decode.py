"""Build an independent set from the probabilities of the nodes.

The nodes are ordered once by probability, and each one is added if none of its neighbours
is in the set. The network is not evaluated again.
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
