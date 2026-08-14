"""Train the GCN on the synthetic corpus.

Run:  .venv/bin/python scripts/train_gcn.py --data-dir data/synthetic_train \
          --epochs 60 --out checkpoints/gcn.pt
"""

import argparse
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F
from torch_geometric.loader import DataLoader

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from dataset import SyntheticMISDataset
from model import MISNet


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default="data/synthetic_train")
    ap.add_argument("--epochs", type=int, default=60)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--val-frac", type=float, default=0.1)
    ap.add_argument("--hidden-dim", type=int, default=32)
    ap.add_argument("--n-layers", type=int, default=4)
    ap.add_argument("--out", type=str, default="checkpoints/gcn.pt")
    ap.add_argument("--device", type=str, default="cpu", choices=["cpu", "mps"])
    args = ap.parse_args()

    device = args.device
    print(f"device: {device}", flush=True)

    full = SyntheticMISDataset(args.data_dir)
    n_val = max(1, int(len(full) * args.val_frac))
    n_train = len(full) - n_val
    train_set, val_set = torch.utils.data.random_split(
        full, [n_train, n_val], generator=torch.Generator().manual_seed(0))
    print(f"{n_train} train graphs, {n_val} val graphs")

    train_loader = DataLoader(train_set, batch_size=args.batch_size, shuffle=True)
    val_loader = DataLoader(val_set, batch_size=args.batch_size)
    print(f"{len(train_loader)} train batches, {len(val_loader)} val batches", flush=True)

    model = MISNet(hidden_dim=args.hidden_dim, n_layers=args.n_layers).to(device)
    opt = torch.optim.Adam(model.parameters(), lr=args.lr)
    print("model built, starting training", flush=True)

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    best_val = float("inf")
    t0 = time.perf_counter()

    for epoch in range(1, args.epochs + 1):
        model.train()
        train_loss = 0.0
        n_nodes = 0
        for bi, batch in enumerate(train_loader):
            if epoch == 1 and bi < 3:
                print(f"  epoch 1 batch {bi}: {batch.num_nodes} nodes, "
                      f"{batch.num_edges} edges", flush=True)
            batch = batch.to(device)
            opt.zero_grad()
            logits = model(batch.x, batch.edge_index)
            loss = F.binary_cross_entropy_with_logits(logits, batch.y)
            loss.backward()
            opt.step()
            train_loss += loss.item() * batch.num_nodes
            n_nodes += batch.num_nodes
            if epoch == 1 and bi < 3:
                print(f"  epoch 1 batch {bi}: done, loss {loss.item():.4f}", flush=True)
        train_loss /= n_nodes

        model.eval()
        val_loss = 0.0
        n_val_nodes = 0
        with torch.no_grad():
            for batch in val_loader:
                batch = batch.to(device)
                logits = model(batch.x, batch.edge_index)
                loss = F.binary_cross_entropy_with_logits(logits, batch.y)
                val_loss += loss.item() * batch.num_nodes
                n_val_nodes += batch.num_nodes
        val_loss /= n_val_nodes

        if val_loss < best_val:
            best_val = val_loss
            torch.save(model.state_dict(), args.out)

        if epoch % 5 == 0 or epoch == 1:
            dt = time.perf_counter() - t0
            print(f"epoch {epoch:3d}  train_loss {train_loss:.4f}  "
                  f"val_loss {val_loss:.4f}  best {best_val:.4f}  ({dt:.0f}s)")

    print(f"\ndone, best val_loss {best_val:.4f}, saved to {args.out}")


if __name__ == "__main__":
    main()
