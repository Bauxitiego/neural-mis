"""Synthetic training graph generation: Erdos-Renyi graphs spanning QOBLIB's evaluation
size/density range, each labelled via labeling.best_of_restarts.

QOBLIB instances range 17 to 4,000 nodes; density from sparse (farm, ~0.14) to dense
(C4000-5, ~0.5). Training graphs are drawn across that range so the GCN sees a spread,
not one fixed size — SPEC.md's Gate 2 checks whether this transfers to QOBLIB's harder,
differently-structured families at all.
"""

import networkx as nx
import numpy as np

# (min_n, max_n) log-uniform, and a density range to sample per graph
N_RANGE = (20, 2000)
DENSITY_RANGE = (0.05, 0.5)


def sample_er_graph(rng):
    n = int(np.exp(rng.uniform(np.log(N_RANGE[0]), np.log(N_RANGE[1]))))
    p = rng.uniform(*DENSITY_RANGE)
    seed = int(rng.integers(0, 2**31))
    g = nx.erdos_renyi_graph(n, p, seed=seed)
    return g, dict(n=n, p=p, seed=seed, family="er")


def sample_small_world_graph(rng):
    """Watts-Strogatz: unlike ER, this has real excess clustering by construction
    (starts from a ring lattice, randomly rewires a fraction of edges), added because
    Gate 1 found the pure-ER-trained model fails on keller instances, which have
    meaningfully higher clustering than an ER graph at the same density (notes/05-keller-graphs.md).
    """
    n = int(np.exp(rng.uniform(np.log(N_RANGE[0]), np.log(N_RANGE[1]))))
    # k must be even and < n for networkx's watts_strogatz_graph
    density = rng.uniform(*DENSITY_RANGE)
    k = max(2, int(density * n) // 2 * 2)
    k = min(k, n - 1 if (n - 1) % 2 == 0 else n - 2)
    rewire_p = rng.uniform(0.05, 0.4)  # low rewiring keeps clustering high
    seed = int(rng.integers(0, 2**31))
    g = nx.watts_strogatz_graph(n, k, rewire_p, seed=seed)
    return g, dict(n=n, p=rewire_p, seed=seed, family="ws", k=k)


def sample_training_graph(rng, ws_fraction=0.3):
    """Mix of ER and small-world graphs. ws_fraction controls how much of the
    diversified corpus is small-world versus plain ER."""
    if rng.uniform() < ws_fraction:
        return sample_small_world_graph(rng)
    return sample_er_graph(rng)
