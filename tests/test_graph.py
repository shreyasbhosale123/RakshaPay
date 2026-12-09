"""Tests for Module 3 (graph construction) and the GNN feasibility code."""

import pandas as pd
import pytest
import torch

from src.graph_learning.gnn import mean_aggregate, prepare_graph_tensors, run_gnn_feasibility
from src.graph_learning.graph_builder import build_transaction_graph, export_graph, graph_statistics, plot_degree_distribution
from src.preprocessing.features import build_features
from src.preprocessing.split import split_indices


@pytest.fixture
def tiny():
    # Hand-made example: A->B twice (one fraud), B->M1 payment, C->B.
    return pd.DataFrame({
        "step": [1, 2, 3, 4], "type": ["TRANSFER", "TRANSFER", "PAYMENT", "CASH_OUT"],
        "amount": [100.0, 50.0, 10.0, 5.0], "nameOrig": ["A", "A", "B", "C"], "nameDest": ["B", "B", "M1", "B"],
        "isFraud": [1, 0, 0, 0],
    })


def test_graph_nodes_edges_and_attributes(tiny):
    g = build_transaction_graph(tiny, max_edges=None)
    assert g.number_of_nodes() == 4          # A, B, C, M1
    assert g.number_of_edges() == 4          # multigraph keeps both A->B transactions
    assert g.nodes["M1"]["kind"] == "merchant" and g.nodes["A"]["kind"] == "customer"
    labels = sorted(d["isFraud"] for _, _, d in g.edges("A", data=True))
    assert labels == [0, 1]


def test_graph_statistics(tiny):
    s = graph_statistics(build_transaction_graph(tiny, None))
    assert s["fraud_edges"] == 1 and s["nodes_touching_fraud"] == 2
    assert s["max_in_degree"] == 3            # B receives 3 transactions
    assert s["weakly_connected_components"] == 1
    assert s["merchants"] == 1


def test_graph_sample_limit(clean_df):
    g = build_transaction_graph(clean_df, max_edges=500, seed=0)
    assert g.number_of_edges() == 500
    with pytest.raises(ValueError):
        build_transaction_graph(clean_df, max_edges=0)


def test_graph_export_and_plot(tiny, tmp_path):
    g = build_transaction_graph(tiny, None)
    paths = export_graph(g, tmp_path)
    assert all(p.exists() for p in paths.values())
    assert len(pd.read_csv(paths["edges_csv"])) == 4
    assert plot_degree_distribution(g, tmp_path / "deg.png").exists()


def test_mean_aggregate():
    h = torch.tensor([[1.0], [3.0], [10.0]])
    src = torch.tensor([0, 1])  # 0->2 and 1->2
    dst = torch.tensor([2, 2])
    out = mean_aggregate(h, src, dst, 3)
    assert torch.allclose(out, torch.tensor([[0.0], [0.0], [2.0]]))


def test_gnn_tensors_use_train_edges_only(clean_df):
    X, _ = build_features(clean_df)
    tr, te = split_indices(clean_df, "stratified", 0.2, seed=0)
    g = prepare_graph_tensors(clean_df, X, tr, te)
    assert g.mp_src.numel() == len(tr)                    # message passing only over training edges
    assert int(g.train_mask.sum()) == len(tr) and int(g.test_mask.sum()) == len(te)
    assert not (g.train_mask & g.test_mask).any()
    # node in-count feature must equal training in-degree (no test information)
    in_counts = torch.zeros(g.num_nodes).index_add_(0, g.mp_dst, torch.ones(len(tr)))
    assert torch.allclose(g.node_x[:, 1], torch.log1p(in_counts))


def test_gnn_feasibility_runs(clean_df):
    X, _ = build_features(clean_df)
    tr, te = split_indices(clean_df, "stratified", 0.2, seed=0)
    res = run_gnn_feasibility(clean_df, X, tr, te, epochs=5, hidden=8, seed=0)
    assert len(res["models"]) == 2
    for v in res["models"].values():
        assert 0 <= v["test_metrics"]["roc_auc"] <= 1
