"""GCN that gives, for each node, the probability of belonging to a large independent set.

The layers have residual connections. Without them, the representations of the nodes become
very similar after several layers. Several layers are needed because the solution depends on
nodes at a distance of more than one edge.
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
