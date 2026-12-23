"""Compare the GCN with the greedy algorithm on synthetic graphs that were not used for
training.

The graphs have the same distribution as the training data and are generated with a
different seed.

Run:  .venv/bin/python scripts/eval_synthetic.py --checkpoint checkpoints/gcn.pt
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from baseline import greedy_mis
from dimacs import is_independent_set
from gcn_infer import iterative_decode, predict_and_decode
from model import MISNet
from synthetic import sample_er_graph

HELD_OUT_SEED = 999999999  # different from the seed of the training data (20260814)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", type=str, default="checkpoints/gcn.pt")
    ap.add_argument("--n-graphs", type=int, default=50)
    ap.add_argument("--hidden-dim", type=int, default=32)
    ap.add_argument("--n-layers", type=int, default=4)
    ap.add_argument("--device", type=str, default="cpu", choices=["cpu", "mps"])
    ap.add_argument("--decode", type=str, default="iterative", choices=["static", "iterative"])
    args = ap.parse_args()
    decode_fn = iterative_decode if args.decode == "iterative" else predict_and_decode
    print(f"decode: {args.decode}")

    model = MISNet(hidden_dim=args.hidden_dim, n_layers=args.n_layers)
    model.load_state_dict(torch.load(args.checkpoint, map_location=args.device))
    model.to(args.device)

    wins = ties = losses = 0
    greedy_sizes, gcn_sizes = [], []
    for i in range(args.n_graphs):
        rng = np.random.default_rng([HELD_OUT_SEED, i])
        g, params = sample_er_graph(rng)

        greedy_result, _ = greedy_mis(g)
        gcn_result = decode_fn(model, g, device=args.device)
        assert is_independent_set(g, gcn_result), f"GCN produced an invalid set on graph {i}!"

        greedy_sizes.append(len(greedy_result))
        gcn_sizes.append(len(gcn_result))
        if len(gcn_result) > len(greedy_result):
            wins += 1
        elif len(gcn_result) == len(greedy_result):
            ties += 1
        else:
            losses += 1

    mean_greedy = sum(greedy_sizes) / len(greedy_sizes)
    mean_gcn = sum(gcn_sizes) / len(gcn_sizes)
    print(f"{args.n_graphs} held-out synthetic graphs (never in training)")
    print(f"mean greedy size: {mean_greedy:.2f}")
    print(f"mean GCN size:    {mean_gcn:.2f}")
    print(f"wins {wins}, ties {ties}, losses {losses}")

    if wins > losses and mean_gcn > mean_greedy * 1.02:
        print("\nThe mean set of the GCN is more than 2% larger than the one of greedy.")
    else:
        print("\nThe GCN does not give a clear improvement over greedy.")


if __name__ == "__main__":
    main()
