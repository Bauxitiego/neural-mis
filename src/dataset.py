"""PyTorch Geometric dataset for the synthetic training graphs.

The features of each node are a constant and its normalised degree. The target is the
fraction of good solutions that contain the node. A graph can have many solutions of the
same size, and using only one of them as the label would penalise the others.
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

        # PyG needs both directions of each edge
        edge_index = np.concatenate([edges, edges[:, ::-1]], axis=0).T
        edge_index = torch.tensor(edge_index, dtype=torch.long)

        return Data(
            x=torch.tensor(x, dtype=torch.float32),
            edge_index=edge_index,
            y=torch.tensor(d["soft_label"], dtype=torch.float32),
        )
