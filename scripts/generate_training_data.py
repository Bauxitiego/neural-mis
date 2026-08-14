"""Milestone 3: generate the synthetic training corpus.

Checkpointed like the other projects: each graph is saved to its own file immediately,
re-running with the same --out-dir only fills in what's missing.

Run:  .venv/bin/python scripts/generate_training_data.py --n-graphs 500 --restarts 20 \
          --out-dir data/synthetic_train
"""

import argparse
import sys
import time
from pathlib import Path

import networkx as nx
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from labeling import best_of_restarts
from synthetic import sample_training_graph


def existing_indices(out_dir):
    return {int(p.stem.split("_")[1]) for p in out_dir.glob("graph_*.npz")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-graphs", type=int, required=True)
    ap.add_argument("--restarts", type=int, default=20)
    ap.add_argument("--out-dir", type=str, default="data/synthetic_train")
    ap.add_argument("--seed", type=int, default=20260814)
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    done = existing_indices(out_dir)
    todo = [i for i in range(args.n_graphs) if i not in done]
    print(f"{len(done)} graphs already done, {len(todo)} remaining")

    t0 = time.perf_counter()
    for count, i in enumerate(todo, 1):
        rng = np.random.default_rng([args.seed, i])
        g, params = sample_training_graph(rng)
        best, freq, node_index = best_of_restarts(g, args.restarts, rng)

        edges = np.array(g.edges, dtype=np.int32)
        soft_label = freq  # indexed by node_index order, i.e. list(g.nodes) order
        hard_label = np.array([1 if n in best else 0 for n in node_index], dtype=np.int8)

        np.savez(out_dir / f"graph_{i:05d}.npz",
                 n=params["n"], p=params["p"], er_seed=params["seed"],
                 edges=edges, soft_label=soft_label, hard_label=hard_label,
                 best_size=len(best))

        if count % 20 == 0 or count == len(todo):
            dt = time.perf_counter() - t0
            rate = count / dt
            eta = (len(todo) - count) / rate if rate > 0 else float("inf")
            print(f"  {count}/{len(todo)} done, {dt:.0f}s elapsed, "
                  f"{rate:.2f} graphs/s, ETA {eta/60:.1f} min")

    print(f"\nfinished: {len(existing_indices(out_dir))}/{args.n_graphs} graphs on disk")


if __name__ == "__main__":
    main()
