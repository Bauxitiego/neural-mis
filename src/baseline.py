"""Greedy algorithm for the Maximum Independent Set problem.

The node with the lowest degree is added to the set, the node and its neighbours are
removed, and the process is repeated.
"""

import time

import networkx as nx


def greedy_mis(g):
    """Returns (set of nodes, time in seconds).

    There is one step for each node of the resulting set. On dense graphs, such as C4000-5,
    the number of steps is small.
    """
    t0 = time.perf_counter()
    remaining = g.copy()
    result = set()
    while remaining.number_of_nodes() > 0:
        node = min(remaining.nodes, key=remaining.degree)
        result.add(node)
        to_remove = [node, *remaining.neighbors(node)]
        remaining.remove_nodes_from(to_remove)
    return result, time.perf_counter() - t0
