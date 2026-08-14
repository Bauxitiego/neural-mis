"""GCN: per-node probability of membership in a good independent set.

Residual connections between graph-conv layers, since a plain deep GCN over-smooths
(every node's representation converges to the graph average past a handful of layers).
Depth matters here more than in most GNN tasks: MIS membership depends on structure
several hops away (a node's independence depends on its neighbours, which depend on
theirs), so this is deeper than a typical node-classification GCN.
"""

import torch
import torch.nn.functional as F
from torch_geometric.nn import GCNConv


class MISNet(torch.nn.Module):
    def __init__(self, in_dim=2, hidden_dim=64, n_layers=10):
        super().__init__()
        self.input_proj = torch.nn.Linear(in_dim, hidden_dim)
        self.convs = torch.nn.ModuleList(
            [GCNConv(hidden_dim, hidden_dim) for _ in range(n_layers)])
        self.norms = torch.nn.ModuleList(
            [torch.nn.LayerNorm(hidden_dim) for _ in range(n_layers)])
        self.output_proj = torch.nn.Linear(hidden_dim, 1)

    def forward(self, x, edge_index):
        h = self.input_proj(x)
        for conv, norm in zip(self.convs, self.norms):
            h = h + F.relu(norm(conv(h, edge_index)))
        return self.output_proj(h).squeeze(-1)  # logits, one per node
