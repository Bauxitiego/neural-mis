"""PyTorch Geometric dataset for the synthetic training corpus.

Node features are a constant bias plus normalised degree — informative enough for the
GCN to at least recover degree-based greedy from layer zero, with the graph-conv layers
providing the multi-hop structural signal greedy can't see. Training target is the soft
label (fraction of near-best local-search restarts containing each node), not the single
best solution: MIS has many symmetric optima, and supervising on one arbitrary tie-break
would teach the network to be confidently wrong about the others.
"""

from pathlib import Path

import numpy as np
import torch
from torch_geometric.data import Data, Dataset


class SyntheticMISDataset(Dataset):
    def __init__(self, data_dir):
        super().__init__()
        self.files = sorted(Path(data_dir).glob("graph_*.npz"))

    def len(self):
        return len(self.files)

    def get(self, idx):
        d = np.load(self.files[idx])
        n = int(d["n"])
        edges = d["edges"]  # (m, 2), undirected, one direction per row

        degree = np.zeros(n, dtype=np.float32)
        for u, v in edges:
            degree[u] += 1
            degree[v] += 1
        max_deg = max(degree.max(), 1.0)
        x = np.stack([np.ones(n, dtype=np.float32), degree / max_deg], axis=1)

        # PyG expects both directions explicitly
        edge_index = np.concatenate([edges, edges[:, ::-1]], axis=0).T
        edge_index = torch.tensor(edge_index, dtype=torch.long)

        return Data(
            x=torch.tensor(x, dtype=torch.float32),
            edge_index=edge_index,
            y=torch.tensor(d["soft_label"], dtype=torch.float32),
        )
