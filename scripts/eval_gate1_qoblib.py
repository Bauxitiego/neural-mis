"""Gate 1: does the trained GCN beat classical greedy on QOBLIB, measured against exact
ground truth?

Run:  .venv/bin/python scripts/eval_gate1_qoblib.py --checkpoint checkpoints/gcn.pt
"""

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from baseline import greedy_mis
from dimacs import instance_paths, is_independent_set, load_graph, load_solution
from families import family_of
from gcn_infer import iterative_decode
from model import MISNet

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "qoblib-07-independentset"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", type=str, default="checkpoints/gcn.pt")
    ap.add_argument("--hidden-dim", type=int, default=32)
    ap.add_argument("--n-layers", type=int, default=4)
    ap.add_argument("--device", type=str, default="cpu", choices=["cpu", "mps"])
    args = ap.parse_args()

    model = MISNet(hidden_dim=args.hidden_dim, n_layers=args.n_layers)
    model.load_state_dict(torch.load(args.checkpoint, map_location=args.device))
    model.to(args.device)

    rows = []
    for name, proven_optimal, inst_path, sol_path in instance_paths(DATA_DIR):
        g = load_graph(inst_path)
        sol_nodes, claimed = load_solution(sol_path)
        reference = claimed if claimed is not None else len(sol_nodes)

        greedy_result, _ = greedy_mis(g)
        gcn_result = iterative_decode(model, g, device=args.device)
        assert is_independent_set(g, gcn_result), f"GCN produced an invalid set on {name}!"

        rows.append(dict(
            name=name, family=family_of(name), n=g.number_of_nodes(),
            reference=reference,
            greedy_ratio=len(greedy_result) / reference,
            gcn_ratio=len(gcn_result) / reference,
            gcn_wins=len(gcn_result) > len(greedy_result),
            gcn_ties=len(gcn_result) == len(greedy_result),
            gcn_loses=len(gcn_result) < len(greedy_result),
        ))

    name_w = max(len(r["name"]) for r in rows)
    print(f"{'instance':<{name_w}}  {'family':<24} {'greedy':>7} {'gcn':>7} {'delta':>7}")
    for r in sorted(rows, key=lambda r: (r["family"], r["name"])):
        delta = r["gcn_ratio"] - r["greedy_ratio"]
        print(f"{r['name']:<{name_w}}  {r['family']:<24} {r['greedy_ratio']:>7.3f} "
              f"{r['gcn_ratio']:>7.3f} {delta:>+7.3f}")

    print(f"\n{'family':<24} {'n':>4} {'greedy mean':>12} {'gcn mean':>10} "
          f"{'wins':>5} {'ties':>5} {'losses':>7}")
    by_family = defaultdict(list)
    for r in rows:
        by_family[r["family"]].append(r)
    for family in sorted(by_family):
        frows = by_family[family]
        g_mean = sum(r["greedy_ratio"] for r in frows) / len(frows)
        n_mean = sum(r["gcn_ratio"] for r in frows) / len(frows)
        wins = sum(r["gcn_wins"] for r in frows)
        ties = sum(r["gcn_ties"] for r in frows)
        losses = sum(r["gcn_loses"] for r in frows)
        print(f"{family:<24} {len(frows):>4} {g_mean:>12.3f} {n_mean:>10.3f} "
              f"{wins:>5} {ties:>5} {losses:>7}")

    total_wins = sum(r["gcn_wins"] for r in rows)
    total_ties = sum(r["gcn_ties"] for r in rows)
    total_losses = sum(r["gcn_loses"] for r in rows)
    print(f"\noverall: {total_wins} wins, {total_ties} ties, {total_losses} losses "
          f"out of {len(rows)} instances")

    if total_wins > total_losses and total_wins >= len(rows) * 0.4:
        print("\nGATE 1: PASS (directionally) -- GCN beats greedy more often than it "
              "loses, on a real fraction of instances. See per-family table for where.")
    else:
        print("\nGATE 1: does not clearly beat greedy. Not a pass -- see per-family "
              "table to find out where and why before iterating.")


if __name__ == "__main__":
    main()
