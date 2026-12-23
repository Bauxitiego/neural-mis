"""Apply the greedy algorithm to the 50 QOBLIB graphs.

The ratio is the size of the set divided by the best known size. It is given for each graph
and for each family.

Run:  .venv/bin/python scripts/run_baseline.py
"""

import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from baseline import greedy_mis
from dimacs import instance_paths, is_independent_set, load_graph, load_solution
from families import family_of

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "qoblib-07-independentset"


def main():
    rows = []
    for name, proven_optimal, inst_path, sol_path in instance_paths(DATA_DIR):
        g = load_graph(inst_path)
        sol_nodes, reference_size = load_solution(sol_path)
        if reference_size is None:
            # this .bst.sol file does not give the objective value; the size of the provided
            # set is used (it is verified by verify_data.py)
            reference_size = len(sol_nodes)

        result, elapsed = greedy_mis(g)
        assert is_independent_set(g, result), f"greedy produced an invalid set on {name}!"

        ratio = len(result) / reference_size
        family = family_of(name)
        rows.append(dict(name=name, family=family, n=g.number_of_nodes(),
                         m=g.number_of_edges(), proven_optimal=proven_optimal,
                         reference=reference_size, achieved=len(result),
                         ratio=ratio, seconds=elapsed))

    name_w = max(len(r["name"]) for r in rows)
    print(f"{'instance':<{name_w}}  {'family':<24} {'n':>6} {'ref':>5} {'greedy':>6} "
          f"{'ratio':>6} {'time':>7}")
    for r in sorted(rows, key=lambda r: (r["family"], r["name"])):
        print(f"{r['name']:<{name_w}}  {r['family']:<24} {r['n']:>6} {r['reference']:>5} "
              f"{r['achieved']:>6} {r['ratio']:>6.3f} {r['seconds']:>6.2f}s")

    print(f"\n{'family':<24} {'n_instances':>12} {'mean ratio':>11} {'min ratio':>10}")
    by_family = defaultdict(list)
    for r in rows:
        by_family[r["family"]].append(r["ratio"])
    for family in sorted(by_family):
        ratios = by_family[family]
        print(f"{family:<24} {len(ratios):>12} {sum(ratios)/len(ratios):>11.3f} "
              f"{min(ratios):>10.3f}")

    overall = [r["ratio"] for r in rows]
    print(f"\noverall mean ratio: {sum(overall)/len(overall):.3f} "
          f"(all the graphs together)")
    print(f"total runtime: {sum(r['seconds'] for r in rows):.1f}s")


if __name__ == "__main__":
    main()
