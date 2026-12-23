"""Generation of the synthetic training graphs.

The QOBLIB graphs have between 17 and 4,000 nodes, with densities from about 0.14 (farm) to
0.5 (C4000-5). The training graphs cover a similar range. The labels come from
labeling.best_of_restarts.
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
    """Watts-Strogatz graph. These graphs have more clustering than Erdos-Renyi graphs. They
    were added to study the results on the keller graphs (notes/05-keller-graphs.md).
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
    """Erdos-Renyi or Watts-Strogatz graph. ws_fraction is the proportion of the second type."""
    if rng.uniform() < ws_fraction:
        return sample_small_world_graph(rng)
    return sample_er_graph(rng)
