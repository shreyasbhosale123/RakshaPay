"""GNN feasibility prototype - edge (transaction) classification in plain PyTorch.

Why plain PyTorch instead of PyTorch Geometric (PyG)?
  The operation we need (average the neighbours' vectors) is ~5 lines with
  `index_add_`. Writing it by hand avoids an extra dependency and makes the
  algorithm visible for the viva. PyG can replace it later.

Task: predict isFraud for each transaction (edge sender -> receiver).

Leakage rules followed here:
  * The message-passing graph contains TRAINING transactions only.
  * Node features are computed from training transactions only and never use labels.
  * Test transactions are scored using embeddings of their endpoints; a test
    account never seen in training simply has zero graph features.
  * Edge-feature scaling statistics come from the training split only.

The script compares the GNN against an "edge-only MLP" that sees exactly the
same transaction features but no graph. If the GNN is not better, the graph
adds no measurable signal on this data - which is a valid, reportable finding.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import torch
from torch import nn

from src.fraud_detection.metrics import compute_metrics


@dataclass
class GraphTensors:
    num_nodes: int
    node_x: torch.Tensor          # [num_nodes, F_node] node features (train-only statistics)
    mp_src: torch.Tensor          # message-passing edges (train only), sender index
    mp_dst: torch.Tensor          # receiver index
    edge_src: torch.Tensor        # endpoints of EVERY transaction to classify
    edge_dst: torch.Tensor
    edge_x: torch.Tensor          # [num_edges, F_edge] transaction features (scaled with train stats)
    y: torch.Tensor               # [num_edges] labels
    train_mask: torch.Tensor
    test_mask: torch.Tensor


NODE_FEATURES = ["log_out_count", "log_in_count", "log_out_amount", "log_in_amount", "is_merchant"]


def prepare_graph_tensors(df: pd.DataFrame, edge_features: pd.DataFrame,
                          train_idx: np.ndarray, test_idx: np.ndarray) -> GraphTensors:
    """Convert a cleaned transaction table into tensors for the GNN."""
    if len(df) != len(edge_features):
        raise ValueError("df and edge_features must be row-aligned")
    accounts = pd.unique(pd.concat([df["nameOrig"], df["nameDest"]], ignore_index=True))
    index_of = {a: i for i, a in enumerate(accounts)}
    src = df["nameOrig"].map(index_of).to_numpy()
    dst = df["nameDest"].map(index_of).to_numpy()
    n = len(accounts)

    # Node features from TRAINING edges only.
    amt = df["amount"].to_numpy(dtype=float)
    out_cnt, in_cnt = np.zeros(n), np.zeros(n)
    out_amt, in_amt = np.zeros(n), np.zeros(n)
    np.add.at(out_cnt, src[train_idx], 1)
    np.add.at(in_cnt, dst[train_idx], 1)
    np.add.at(out_amt, src[train_idx], amt[train_idx])
    np.add.at(in_amt, dst[train_idx], amt[train_idx])
    is_merchant = np.array([str(a).startswith("M") for a in accounts], dtype=float)
    node_x = np.column_stack([np.log1p(out_cnt), np.log1p(in_cnt), np.log1p(out_amt), np.log1p(in_amt), is_merchant])

    ex = edge_features.to_numpy(dtype=np.float32)
    mu, sd = ex[train_idx].mean(axis=0), ex[train_idx].std(axis=0) + 1e-6
    ex = (ex - mu) / sd

    train_mask = np.zeros(len(df), dtype=bool)
    train_mask[train_idx] = True
    test_mask = np.zeros(len(df), dtype=bool)
    test_mask[test_idx] = True
    t = lambda a, dt=torch.float32: torch.as_tensor(np.array(a), dtype=dt)  # noqa: E731  (copy -> writable)
    return GraphTensors(
        num_nodes=n, node_x=t(node_x), mp_src=t(src[train_idx], torch.long), mp_dst=t(dst[train_idx], torch.long),
        edge_src=t(src, torch.long), edge_dst=t(dst, torch.long), edge_x=t(ex),
        y=t(df["isFraud"].to_numpy(), torch.float32), train_mask=t(train_mask, torch.bool), test_mask=t(test_mask, torch.bool),
    )


def mean_aggregate(h: torch.Tensor, from_idx: torch.Tensor, to_idx: torch.Tensor, num_nodes: int) -> torch.Tensor:
    """For every node, average the vectors of nodes that send messages to it.
    Nodes with no incoming messages get a zero vector."""
    summed = torch.zeros(num_nodes, h.size(1), dtype=h.dtype).index_add_(0, to_idx, h[from_idx])
    count = torch.zeros(num_nodes, dtype=h.dtype).index_add_(0, to_idx, torch.ones_like(to_idx, dtype=h.dtype))
    return summed / count.clamp(min=1).unsqueeze(1)


class DirectedSAGELayer(nn.Module):
    """GraphSAGE-style layer for a directed graph:
    h_new = ReLU( W_self*h + W_in*mean(senders' h) + W_out*mean(receivers' h) )."""

    def __init__(self, d_in: int, d_out: int):
        super().__init__()
        self.self_lin = nn.Linear(d_in, d_out)
        self.in_lin = nn.Linear(d_in, d_out, bias=False)
        self.out_lin = nn.Linear(d_in, d_out, bias=False)

    def forward(self, h, src, dst, n):
        from_senders = mean_aggregate(h, src, dst, n)     # messages along sender -> receiver
        from_receivers = mean_aggregate(h, dst, src, n)   # messages along receiver -> sender
        return torch.relu(self.self_lin(h) + self.in_lin(from_senders) + self.out_lin(from_receivers))


class EdgeGNN(nn.Module):
    """2 message-passing layers produce account embeddings; an MLP scores each
    transaction from [sender embedding, receiver embedding, transaction features]."""

    def __init__(self, d_node: int, d_edge: int, hidden: int = 32):
        super().__init__()
        self.l1 = DirectedSAGELayer(d_node, hidden)
        self.l2 = DirectedSAGELayer(hidden, hidden)
        self.head = nn.Sequential(nn.Linear(2 * hidden + d_edge, hidden), nn.ReLU(), nn.Linear(hidden, 1))

    def forward(self, g: GraphTensors) -> torch.Tensor:
        h = self.l1(g.node_x, g.mp_src, g.mp_dst, g.num_nodes)
        h = self.l2(h, g.mp_src, g.mp_dst, g.num_nodes)
        z = torch.cat([h[g.edge_src], h[g.edge_dst], g.edge_x], dim=1)
        return self.head(z).squeeze(1)  # logits


class EdgeOnlyMLP(nn.Module):
    """Control model: same transaction features, no graph."""

    def __init__(self, d_edge: int, hidden: int = 32):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d_edge, hidden), nn.ReLU(), nn.Linear(hidden, hidden), nn.ReLU(), nn.Linear(hidden, 1))

    def forward(self, g: GraphTensors) -> torch.Tensor:
        return self.net(g.edge_x).squeeze(1)


def train_full_batch(model: nn.Module, g: GraphTensors, epochs: int = 30, lr: float = 0.01, seed: int = 42) -> list[float]:
    """Full-batch training on training edges with a positive-class weight."""
    torch.manual_seed(seed)
    y_tr = g.y[g.train_mask]
    pos = y_tr.sum().clamp(min=1)
    loss_fn = nn.BCEWithLogitsLoss(pos_weight=(len(y_tr) - pos) / pos)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    losses = []
    for _ in range(epochs):
        model.train()
        opt.zero_grad()
        loss = loss_fn(model(g)[g.train_mask], y_tr)
        loss.backward()
        opt.step()
        losses.append(float(loss.detach()))
    return losses



def run_gnn_feasibility(
    df: pd.DataFrame,
    edge_features: pd.DataFrame,
    train_idx: np.ndarray,
    test_idx: np.ndarray,
    epochs: int = 30,
    hidden: int = 32,
    seed: int = 42,
) -> dict:
    """Train and evaluate GraphSAGE and Edge-only MLP.

    Report account-history availability using training-only node features.
    """

    g = prepare_graph_tensors(
        df,
        edge_features,
        train_idx,
        test_idx,
    )

    # Node feature 0 = log outgoing training transaction count.
    # Node feature 1 = log incoming training transaction count.
    test_src_features = g.node_x[
        g.edge_src[g.test_mask], :2
    ]

    test_dst_features = g.node_x[
        g.edge_dst[g.test_mask], :2
    ]

    # An account is seen if it has previous incoming OR outgoing activity.
    sender_seen = (test_src_features > 0).any(dim=1)
    receiver_seen = (test_dst_features > 0).any(dim=1)

    both_seen = sender_seen & receiver_seen
    at_least_one_seen = sender_seen | receiver_seen

    def percentage(mask: torch.Tensor) -> float:
        if mask.numel() == 0:
            return 0.0
        return float(mask.float().mean().item() * 100.0)

    out = {
        "num_nodes": int(g.num_nodes),
        "message_passing_edges": int(g.mp_src.numel()),
        "test_edges": int(g.test_mask.sum().item()),

        "test_edges_with_unseen_sender_pct": percentage(
            ~sender_seen
        ),

        "test_edges_sender_without_prior_outgoing_pct": percentage(
            test_src_features[:, 0] == 0
        ),

        "test_edges_with_unseen_receiver_pct": percentage(
            ~receiver_seen
        ),

        "test_edges_with_both_endpoints_seen_pct": percentage(
            both_seen
        ),

        "test_edges_with_at_least_one_endpoint_seen_pct": percentage(
            at_least_one_seen
        ),

        "test_edges_with_both_endpoints_unseen_pct": percentage(
            ~at_least_one_seen
        ),

        "models": {},
    }

    models_to_run = [
        ("GNN (2-layer directed SAGE)", "gnn"),
        ("Edge-only MLP (no graph)", "mlp"),
    ]

    for name, model_type in models_to_run:
        torch.manual_seed(seed)

        if model_type == "gnn":
            model = EdgeGNN(
                g.node_x.size(1),
                g.edge_x.size(1),
                hidden,
            )
        else:
            model = EdgeOnlyMLP(
                g.edge_x.size(1),
                hidden,
            )

        losses = train_full_batch(
            model,
            g,
            epochs=epochs,
            seed=seed,
        )

        model.eval()

        with torch.no_grad():
            scores = (
                torch.sigmoid(model(g))[g.test_mask]
                .cpu()
                .numpy()
            )

        metrics = compute_metrics(
            g.y[g.test_mask].cpu().numpy(),
            scores,
        )

        out["models"][name] = {
            "train_loss_first": losses[0] if losses else None,
            "train_loss_last": losses[-1] if losses else None,
            "test_metrics": metrics,
        }

    return out
