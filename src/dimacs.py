"""DIMACS graph and QOBLIB solution format, read-only.

Format reference: data/qoblib-07-independentset/PROVENANCE.md and the source repo's
instances/README.md. Comment lines start with 'c', the size line is 'p edge n m',
edges are '1 e v_i v_j' with 1-indexed nodes.
"""

from pathlib import Path

import networkx as nx


def load_graph(path):
    """Parse a .gph DIMACS-format file into a networkx Graph, 0-indexed."""
    g = nx.Graph()
    n_declared = m_declared = None
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("c"):
                continue
            if line.startswith("p"):
                _, kind, n, m = line.split()
                assert kind == "edge", f"unexpected problem kind {kind!r} in {path}"
                n_declared, m_declared = int(n), int(m)
                g.add_nodes_from(range(n_declared))
            elif line.startswith("e"):
                _, u, v = line.split()
                g.add_edge(int(u) - 1, int(v) - 1)
            else:
                raise ValueError(f"unrecognised line in {path}: {line!r}")
    assert g.number_of_nodes() == n_declared, (
        f"{path}: declared {n_declared} nodes, graph has {g.number_of_nodes()}")
    assert g.number_of_edges() == m_declared, (
        f"{path}: declared {m_declared} edges, graph has {g.number_of_edges()}")
    return g


def load_solution(path):
    """Parse a .sol file: comment lines starting with '#', then one 1-indexed node
    per line (the independent set), and an 'Objective value = k' comment giving the
    claimed size."""
    nodes = []
    claimed_size = None
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if line.startswith("#"):
                if "Objective value" in line:
                    claimed_size = int(line.split("=")[-1].strip())
                continue
            nodes.append(int(line) - 1)
    return set(nodes), claimed_size


def is_independent_set(g, nodes):
    """True if no two nodes in the set are adjacent in g."""
    for u in nodes:
        for v in g.neighbors(u):
            if v in nodes:
                return False
    return True


def instance_paths(data_dir):
    """Yield (name, is_proven_optimal, instance_path, solution_path) for every
    instance in a QOBLIB independent-set data directory."""
    data_dir = Path(data_dir)
    inst_dir = data_dir / "instances"
    sol_dir = data_dir / "solutions"
    for inst_path in sorted(inst_dir.glob("*.gph")):
        name = inst_path.stem
        opt_path = sol_dir / f"{name}.opt.sol"
        bst_path = sol_dir / f"{name}.bst.sol"
        if opt_path.exists():
            yield name, True, inst_path, opt_path
        elif bst_path.exists():
            yield name, False, inst_path, bst_path
        else:
            raise FileNotFoundError(f"no solution file for {name}")
