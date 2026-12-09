"""Tests for account-level simulated-institution graph partitioning."""
import pandas as pd
import pytest

from src.graph_learning.partition import (
    assign_customer_accounts,
    annotate_transaction_edges,
    build_client_graph,
    run_account_partition,
)


@pytest.fixture
def sample_edges():
    return pd.DataFrame({
        "src": ["C1", "C2", "C3", "C1", "C4", "C2"],
        "dst": ["C2", "C1", "C4", "M1", "C3", "M1"],
        "step": [1, 2, 3, 4, 5, 6],
        "type": ["TRANSFER", "CASH_OUT", "TRANSFER", "PAYMENT", "TRANSFER", "PAYMENT"],
        "amount": [10.0, 20.0, 30.0, 5.0, 7.0, 8.0],
        "isFraud": [0, 1, 0, 0, 0, 0],
    })


def test_assigns_every_customer_once_and_reproducibly(sample_edges):
    first = assign_customer_accounts(sample_edges, num_clients=3, seed=7)
    second = assign_customer_accounts(sample_edges, num_clients=3, seed=7)
    assert first == second
    assert set(first) == {"C1", "C2", "C3", "C4"}
    assert set(first.values()).issubset({0, 1, 2})


def test_rejects_invalid_client_count(sample_edges):
    with pytest.raises(ValueError):
        assign_customer_accounts(sample_edges, num_clients=1)


def test_edge_categories_are_account_based(sample_edges):
    assignments = {"C1": 0, "C2": 0, "C3": 1, "C4": 1}
    tagged = annotate_transaction_edges(sample_edges, assignments)
    assert tagged.loc[0, "edge_scope"] == "internal"
    assert tagged.loc[2, "edge_scope"] == "internal"
    assert tagged.loc[3, "edge_scope"] == "merchant_external"
    assert tagged.loc[4, "edge_scope"] == "internal"
    assert tagged.loc[1, "edge_scope"] == "internal"
    assert tagged.loc[5, "edge_scope"] == "merchant_external"


def test_local_graph_keeps_remote_receiver_stub(sample_edges):
    assignments = {"C1": 0, "C2": 1, "C3": 1, "C4": 2}
    tagged = annotate_transaction_edges(sample_edges, assignments)
    client_zero_edges = tagged[tagged["transaction_client"] == 0]
    graph = build_client_graph(client_zero_edges, assignments, client_id=0)
    assert graph.nodes["C1"]["node_role"] == "owned"
    assert graph.nodes["C2"]["node_role"] == "remote_boundary"
    assert graph.has_edge("C1", "C2")


def test_exports_partition_summary_and_conserves_edges(sample_edges, tmp_path):
    summary = run_account_partition(sample_edges, tmp_path, num_clients=3, seed=7)
    assert summary["input_transaction_edges"] == 6
    assert (tmp_path / "account_assignments.csv").exists()
    assert (tmp_path / "boundary_edges.csv").exists()
    assert (tmp_path / "partition_summary.json").exists()
    assert sum(x["local_transaction_edges"] for x in summary["institution_summaries"]) == 6
    for client_id in range(1, 4):
        assert (tmp_path / f"institution_{client_id}_graph.graphml").exists()
        assert (tmp_path / f"institution_{client_id}_edges.csv").exists()
