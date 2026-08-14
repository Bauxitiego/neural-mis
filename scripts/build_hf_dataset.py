"""Convert the synthetic training corpus (data/synthetic_train/*.npz) into the
parquet format published to the Hub, matching this account's other dataset (see
Bauxitiego/surface-code-syndromes).

Split is a simple, explicit index split (first 450 = train, last 50 = validation), not
a reconstruction of the exact random subset PyTorch's random_split picked during actual
training (which used a from-seed shuffle internally) -- documented as such in the
dataset card rather than implying false precision.

Run:  .venv/bin/python scripts/build_hf_dataset.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "synthetic_train"
OUT_DIR = Path(__file__).resolve().parent.parent / "hf_dataset"


def load_all():
    rows = []
    for f in sorted(DATA_DIR.glob("graph_*.npz")):
        d = np.load(f)
        graph_id = int(f.stem.split("_")[1])
        edges = d["edges"]
        rows.append(dict(
            graph_id=graph_id,
            n=int(d["n"]),
            density_p=float(d["p"]),
            er_seed=int(d["er_seed"]),
            edge_src=edges[:, 0].astype(np.int32).tolist(),
            edge_dst=edges[:, 1].astype(np.int32).tolist(),
            soft_label=d["soft_label"].astype(np.float32).tolist(),
            hard_label=d["hard_label"].astype(np.int8).tolist(),
            best_size=int(d["best_size"]),
        ))
    return pd.DataFrame(rows).sort_values("graph_id").reset_index(drop=True)


def main():
    df = load_all()
    print(f"{len(df)} graphs, n range {df['n'].min()}-{df['n'].max()}, "
          f"density range {df['density_p'].min():.3f}-{df['density_p'].max():.3f}")

    OUT_DIR.mkdir(exist_ok=True)
    train_df = df.iloc[:450]
    val_df = df.iloc[450:]

    train_df.to_parquet(OUT_DIR / "train.parquet", index=False)
    val_df.to_parquet(OUT_DIR / "validation.parquet", index=False)
    print(f"train.parquet: {len(train_df)} rows")
    print(f"validation.parquet: {len(val_df)} rows")


if __name__ == "__main__":
    main()
