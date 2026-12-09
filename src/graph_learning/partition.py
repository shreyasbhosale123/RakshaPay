"""Account-level partitioning for RakshaPay's simulated institutions.

This module partitions customer accounts (not transaction rows) into three
simulated institutions. PaySim has no real bank-ownership field, so this is a
reproducible experimental assignment, not ground-truth institution ownership.

Transactions are assigned to the institution that owns the sender account.
Customer-to-customer edges are labelled internal or cross-client boundary;
customer-to-merchant edges are labelled merchant_external.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd


def _is_merchant(account: Any) -> bool:
    return str(account).startswith("M")


def assign_customer_accounts(
    edges: pd.DataFrame, num_clients: int = 3, seed: int = 42
) -> dict[str, int]:
    """Assign every customer account to exactly one balanced client.

    Assignment depends only on account IDs and the seed, never on fraud labels.
    """
    if num_clients < 2:
        raise ValueError("num_clients must be at least 2 for institution partitioning")
    required = {"src", "dst"}
    missing = required.difference(edges.columns)
    if missing:
        raise ValueError(f"edges is missing required columns: {sorted(missing)}")

    accounts: set[str] = set()
    for col in ("src", "dst"):
        accounts.update(str(value) for value in edges[col].dropna() if not _is_merchant(value))
    if not accounts:
        raise ValueError("No customer accounts were found in the graph edges")

    ordered = np.array(sorted(accounts), dtype=object)
    rng = np.random.default_rng(seed)
    shuffled = ordered[rng.permutation(len(ordered))]
    groups = np.array_split(shuffled, num_clients)

    assignments: dict[str, int] = {}
    for client_id, group in enumerate(groups):
        for account in group.tolist():
            assignments[str(account)] = int(client_id)
    return assignments


def annotate_transaction_edges(
    edges: pd.DataFrame, account_to_client: dict[str, int]
) -> pd.DataFrame:
    """Attach sender/receiver ownership and transaction-scope labels."""
    required = {"src", "dst"}
    missing = required.difference(edges.columns)
    if missing:
        raise ValueError(f"edges is missing required columns: {sorted(missing)}")

    out = edges.copy().reset_index(drop=True)
    out["edge_id"] = np.arange(len(out), dtype=np.int64)
    out["src"] = out["src"].astype(str)
    out["dst"] = out["dst"].astype(str)
    out["source_client"] = out["src"].map(account_to_client)
    out["destination_client"] = out["dst"].map(account_to_client)

    # The PaySim use case has customer-originated transactions. For robustness,
    # if a merchant is the source, assign the row to the customer destination's
    # institution; a merchant-to-merchant row is not attributable to a client.
    out["transaction_client"] = out["source_client"]
    merchant_source = out["source_client"].isna()
    out.loc[merchant_source, "transaction_client"] = out.loc[merchant_source, "destination_client"]
    if out["transaction_client"].isna().any():
        bad = out.loc[out["transaction_client"].isna(), ["src", "dst"]].head(5)
        raise ValueError(
            "Found transactions with no customer-owned endpoint; cannot assign "
            f"them to a simulated institution. Examples: {bad.to_dict('records')}"
        )
    out["transaction_client"] = out["transaction_client"].astype(int)

    src_merchant = out["src"].map(_is_merchant)
    dst_merchant = out["dst"].map(_is_merchant)
    out["edge_scope"] = np.select(
        [src_merchant | dst_merchant,
         out["source_client"].eq(out["destination_client"])],
        ["merchant_external", "internal"],
        default="boundary",
    )
    # Keep a simple display label for human-readable CSVs.
    out["institution"] = out["transaction_client"].map(lambda value: f"institution_{value + 1}")
    return out


def _node_attributes(account: str, client_id: int, local_client: int) -> dict[str, Any]:
    if _is_merchant(account):
        return {"kind": "merchant", "owner_client": "external", "node_role": "external_merchant"}
    role = "owned" if client_id == local_client else "remote_boundary"
    return {"kind": "customer", "owner_client": int(client_id), "node_role": role}


def build_client_graph(
    client_edges: pd.DataFrame, account_to_client: dict[str, int], client_id: int
) -> nx.MultiDiGraph:
    """Build a sender-owned local graph, retaining remote endpoint stubs."""
    graph = nx.MultiDiGraph(client_id=int(client_id), institution=f"institution_{client_id + 1}")
    for row in client_edges.itertuples(index=False):
        src = str(row.src)
        dst = str(row.dst)
        src_owner = account_to_client.get(src, -1)
        dst_owner = account_to_client.get(dst, -1)
        graph.add_node(src, **_node_attributes(src, src_owner, client_id))
        graph.add_node(dst, **_node_attributes(dst, dst_owner, client_id))

        attrs = {
            "edge_id": int(row.edge_id),
            "step": int(row.step) if hasattr(row, "step") else 0,
            "type": str(row.type) if hasattr(row, "type") else "unknown",
            "amount": float(row.amount) if hasattr(row, "amount") else 0.0,
            "isFraud": int(row.isFraud) if hasattr(row, "isFraud") else 0,
            "edge_scope": str(row.edge_scope),
            "source_client": int(row.source_client) if not pd.isna(row.source_client) else -1,
            "destination_client": int(row.destination_client) if not pd.isna(row.destination_client) else -1,
        }
        graph.add_edge(src, dst, key=int(row.edge_id), **attrs)
    return graph


def run_account_partition(
    edges: pd.DataFrame,
    output_dir: str | Path,
    num_clients: int = 3,
    seed: int = 42,
) -> dict[str, Any]:
    """Create account assignments, boundary ledger and local graph exports."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    assignments = assign_customer_accounts(edges, num_clients=num_clients, seed=seed)
    annotated = annotate_transaction_edges(edges, assignments)

    assignment_df = pd.DataFrame(
        [{"account": account, "client_id": client, "institution": f"institution_{client + 1}"}
         for account, client in sorted(assignments.items())]
    )
    assignment_df.to_csv(output_dir / "account_assignments.csv", index=False)

    boundary = annotated.loc[annotated["edge_scope"] == "boundary"].copy()
    boundary.to_csv(output_dir / "boundary_edges.csv", index=False)
    annotated.to_csv(output_dir / "annotated_transaction_edges.csv", index=False)

    client_summaries: list[dict[str, Any]] = []
    for client_id in range(num_clients):
        local_edges = annotated.loc[annotated["transaction_client"] == client_id].copy()
        local_edges.to_csv(output_dir / f"institution_{client_id + 1}_edges.csv", index=False)
        local_graph = build_client_graph(local_edges, assignments, client_id)
        nx.write_graphml(local_graph, output_dir / f"institution_{client_id + 1}_graph.graphml")

        owned_accounts = sum(owner == client_id for owner in assignments.values())
        fraud_count = int(local_edges["isFraud"].sum()) if "isFraud" in local_edges else 0
        client_summaries.append({
            "client_id": client_id,
            "institution": f"institution_{client_id + 1}",
            "owned_customer_accounts": int(owned_accounts),
            "local_transaction_edges": int(len(local_edges)),
            "local_graph_nodes_including_remote_stubs": int(local_graph.number_of_nodes()),
            "internal_edges": int((local_edges["edge_scope"] == "internal").sum()),
            "boundary_edges": int((local_edges["edge_scope"] == "boundary").sum()),
            "merchant_external_edges": int((local_edges["edge_scope"] == "merchant_external").sum()),
            "fraud_edges": fraud_count,
        })

    summary = {
        "partition_method": "seeded_balanced_random_account_assignment",
        "partition_basis": "customer account IDs only; fraud labels are not used for assignment",
        "ownership_note": "PaySim contains no real institution ownership; institution assignments are simulated.",
        "transaction_ownership_rule": "Each transaction is assigned to the institution owning its customer sender; merchant-source rows use the customer destination owner.",
        "boundary_definition": "A customer-to-customer transaction whose sender and receiver belong to different simulated institutions.",
        "merchant_definition": "Customer-to-merchant or merchant-to-customer interactions are reported separately, not counted as inter-institution boundary edges.",
        "num_clients": int(num_clients),
        "seed": int(seed),
        "customer_accounts_assigned": int(len(assignments)),
        "input_transaction_edges": int(len(annotated)),
        "internal_edges": int((annotated["edge_scope"] == "internal").sum()),
        "boundary_edges": int((annotated["edge_scope"] == "boundary").sum()),
        "merchant_external_edges": int((annotated["edge_scope"] == "merchant_external").sum()),
        "fraud_edges_in_input_graph": int(annotated["isFraud"].sum()) if "isFraud" in annotated else None,
        "institution_summaries": client_summaries,
    }
    (output_dir / "partition_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
