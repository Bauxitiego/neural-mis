"""Label generator for synthetic training graphs: randomized greedy plus (1,2)-exchange
local search, multiple restarts.

Plain min-degree greedy (baseline.py) is deterministic and already shown to be weak on
exactly the hard families (see notes/02-greedy-baseline.md). Training the GCN against that would
teach it to imitate a weak heuristic. This module is stronger and randomized, so
multiple restarts also give a soft per-node "how often did a good solution include
this node" signal, closer in spirit to Li, Chen & Koltun (2018)'s approach of deriving
supervision from several near-optimal solutions per graph rather than one arbitrary
optimum among many symmetric ties.
"""

import networkx as nx
import numpy as np


def randomized_greedy_mis(g, rng):
    """Like baseline.greedy_mis, but breaks ties randomly among low-degree candidates
    instead of always taking the first minimum, so repeated calls explore different
    solutions."""
    remaining = g.copy()
    result = set()
    while remaining.number_of_nodes() > 0:
        degrees = dict(remaining.degree)
        min_deg = min(degrees.values())
        candidates = [n for n, d in degrees.items() if d == min_deg]
        node = candidates[rng.integers(len(candidates))]
        result.add(node)
        remaining.remove_nodes_from([node, *remaining.neighbors(node)])
    return result


def local_search_12_exchange(g, indep_set, rng, max_passes=20):
    """(1,2)-exchange: for a node v in the set, removing it may free two of its
    neighbours that are mutually non-adjacent and not blocked by any other set member.
    If so, swap v out for both, a strict improvement. Repeat until no swap is found or
    max_passes is reached."""
    current = set(indep_set)
    for _ in range(max_passes):
        improved = False
        order = list(current)
        rng.shuffle(order)
        for v in order:
            if v not in current:
                continue
            others = current - {v}
            blocked = set()
            for u in others:
                blocked.update(g.neighbors(u))
            # candidates: v's neighbours, free once v is removed, not blocked by anyone else
            free_neighbors = [u for u in g.neighbors(v) if u not in blocked and u not in others]
            for i in range(len(free_neighbors)):
                for j in range(i + 1, len(free_neighbors)):
                    a, b = free_neighbors[i], free_neighbors[j]
                    if not g.has_edge(a, b):
                        current.discard(v)
                        current.add(a)
                        current.add(b)
                        improved = True
                        break
                if improved:
                    break
            if improved:
                break
        if not improved:
            break
    return current


def best_of_restarts(g, n_restarts, rng):
    """Run randomized greedy + local search n_restarts times. Returns the best
    independent set found and a per-node array of how often each node appeared in a
    solution within one node of the best size found (a soft "is this node usually
    part of a good solution" signal for training)."""
    solutions = []
    for _ in range(n_restarts):
        s = randomized_greedy_mis(g, rng)
        s = local_search_12_exchange(g, s, rng)
        solutions.append(s)

    best = max(solutions, key=len)
    best_size = len(best)
    near_best = [s for s in solutions if len(s) >= best_size - 1]

    nodes = list(g.nodes)
    freq = np.zeros(len(nodes), dtype=np.float32)
    node_index = {n: i for i, n in enumerate(nodes)}
    for s in near_best:
        for n in s:
            freq[node_index[n]] += 1
    freq /= len(near_best)

    return best, freq, node_index
