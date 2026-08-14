"""Classical, no-ML baseline: min-degree greedy construction.

Repeatedly pick the remaining node with smallest degree, add it to the independent set,
remove it and its neighbours, repeat. Cheap, deterministic, no training — the floor any
learned model has to clear to be worth reporting.
"""

import time

import networkx as nx


def greedy_mis(g):
    """Min-degree greedy independent set. Returns (set of nodes, elapsed seconds).

    Each outer step removes the chosen node and all its neighbours, so the number of
    steps equals the size of the resulting set, not the graph's node count — on the
    dense instances (e.g. C4000-5) that keeps this fast despite the O(n) min-degree
    scan per step, since a handful of steps clear the whole graph.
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
