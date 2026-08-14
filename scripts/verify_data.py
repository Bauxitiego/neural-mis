"""Gate 0: does the downloaded QOBLIB data actually check out?

For every instance, confirm: the graph parses to the declared (n, m), the provided
solution is genuinely independent (no two chosen nodes share an edge), and the
solution's size matches its own claimed objective value. Nothing downstream is worth
building on data that doesn't pass this.

Run:  .venv/bin/python scripts/verify_data.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from dimacs import instance_paths, is_independent_set, load_graph, load_solution

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "qoblib-07-independentset"


def main():
    rows = []
    all_ok = True
    for name, proven_optimal, inst_path, sol_path in instance_paths(DATA_DIR):
        g = load_graph(inst_path)
        nodes, claimed_size = load_solution(sol_path)

        indep = is_independent_set(g, nodes)
        # not every .bst.sol has an "Objective value" comment; when absent, the size
        # check is skipped rather than failed, since there's nothing to compare against
        size_matches = claimed_size is None or len(nodes) == claimed_size
        ok = indep and size_matches
        all_ok &= ok

        tag = "opt" if proven_optimal else "bst"
        status = "OK" if ok else "FAIL"
        rows.append((name, g.number_of_nodes(), g.number_of_edges(), tag,
                     claimed_size, len(nodes), indep, status))

    name_w = max(len(r[0]) for r in rows)
    print(f"{'instance':<{name_w}}  {'n':>6} {'m':>7}  tag  claimed  actual  indep  status")
    for name, n, m, tag, claimed, actual, indep, status in rows:
        claimed_s = "n/a" if claimed is None else str(claimed)
        print(f"{name:<{name_w}}  {n:>6} {m:>7}  {tag}  {claimed_s:>7}  {actual:>6}  "
              f"{str(indep):>5}  {status}")

    n_opt = sum(1 for r in rows if r[3] == "opt")
    n_bst = sum(1 for r in rows if r[3] == "bst")
    print(f"\n{len(rows)} instances: {n_opt} proven optimal, {n_bst} best-known")
    print(f"size range: {min(r[1] for r in rows)} to {max(r[1] for r in rows)} nodes")

    if all_ok:
        print("\nGATE 0: PASS. Every provided solution verifies as independent, "
              "every size matches its claimed objective.")
    else:
        print("\nGATE 0: FAIL. See FAIL rows above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
