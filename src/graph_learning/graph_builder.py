"""Module 3 - transaction graph construction with NetworkX.

Representation chosen for PaySim:
  * node  = an account id (nameOrig or nameDest); attribute kind = customer/merchant
  * edge  = one transaction, directed sender -> receiver
  * edge attributes = step, type, amount, isFraud (label)

A MultiDiGraph is used because the same pair of accounts can transact more
than once, and each transaction must keep its own label.

PaySim gives labels per TRANSACTION (edge), not per account and not per ring,
so the supported learning task is edge (transaction) classification. Fraud-ring
or community labels do not exist in PaySim.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd


def build_transaction_graph(df: pd.DataFrame, max_edges: int | None = 50_000, seed: int = 42) -> nx.MultiDiGraph:
    """Build a directed multigraph. If df has more rows than max_edges, a
    reproducible random subset of transactions is used (memory guard)."""
    if max_edges is not None and max_edges <= 0:
        raise ValueError("max_edges must be positive or None")
    if max_edges is not None and len(df) > max_edges:
        df = df.sample(n=max_edges, random_state=seed)

    g = nx.MultiDiGraph()
    for acc in pd.unique(pd.concat([df["nameOrig"], df["nameDest"]], ignore_index=True)):
        g.add_node(acc, kind="merchant" if str(acc).startswith("M") else "customer")
    for row in df.itertuples(index=False):
        g.add_edge(row.nameOrig, row.nameDest, step=int(row.step), type=str(row.type),
                   amount=float(row.amount), isFraud=int(row.isFraud))
    return g


def graph_statistics(g: nx.MultiDiGraph) -> dict:
    """Size, degree, connectivity and label statistics."""
    n, m = g.number_of_nodes(), g.number_of_edges()
    in_deg = np.array([d for _, d in g.in_degree()]) if n else np.array([0])
    out_deg = np.array([d for _, d in g.out_degree()]) if n else np.array([0])
    fraud_edges = sum(1 for *_, d in g.edges(data=True) if d["isFraud"] == 1)
    # Nodes touched by at least one fraud edge (sender or receiver).
    fraud_nodes = {u for u, v, d in g.edges(data=True) if d["isFraud"] == 1} | {
        v for u, v, d in g.edges(data=True) if d["isFraud"] == 1
    }
    wcc = list(nx.weakly_connected_components(g)) if n else []
    wcc_sizes = sorted((len(c) for c in wcc), reverse=True)
    kinds = Counter(nx.get_node_attributes(g, "kind").values())
    return {
        "nodes": n,
        "edges": m,
        "customers": kinds.get("customer", 0),
        "merchants": kinds.get("merchant", 0),
        "density": float(nx.density(g)) if n > 1 else 0.0,
        "mean_in_degree": float(in_deg.mean()),
        "max_in_degree": int(in_deg.max()),
        "mean_out_degree": float(out_deg.mean()),
        "max_out_degree": int(out_deg.max()),
        "nodes_with_total_degree_1_pct": float(np.mean((in_deg + out_deg) == 1) * 100),
        "weakly_connected_components": len(wcc),
        "largest_wcc_nodes": wcc_sizes[0] if wcc_sizes else 0,
        "largest_wcc_share_pct": float(wcc_sizes[0] / n * 100) if wcc_sizes else 0.0,
        "fraud_edges": fraud_edges,
        "fraud_edge_rate": float(fraud_edges / m) if m else 0.0,
        "nodes_touching_fraud": len(fraud_nodes),
        "fraud_edges_by_type": dict(Counter(d["type"] for *_, d in g.edges(data=True) if d["isFraud"] == 1)),
    }


def plot_degree_distribution(g: nx.MultiDiGraph, out_path: Path, title_note: str = "") -> Path:
    in_deg = [d for _, d in g.in_degree()]
    out_deg = [d for _, d in g.out_degree()]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    for ax, deg, label in [(axes[0], in_deg, "in-degree"), (axes[1], out_deg, "out-degree")]:
        counts = Counter(deg)
        xs = sorted(k for k in counts if k > 0)
        ax.loglog(xs, [counts[k] for k in xs], "o", ms=3)
        ax.set(xlabel=label, ylabel="number of accounts", title=f"{label} {title_note}".strip())
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    return out_path


def export_graph(g: nx.MultiDiGraph, out_dir: Path) -> dict[str, Path]:
    """Write an edge list CSV, a node list CSV and a GraphML file.

    The default out_dir is data/processed/, which .gitignore excludes, because
    an exported graph is derived data.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    edges = pd.DataFrame([{"src": u, "dst": v, **d} for u, v, d in g.edges(data=True)])
    nodes = pd.DataFrame([{"account": n, **d} for n, d in g.nodes(data=True)])
    paths = {"edges_csv": out_dir / "graph_edges.csv", "nodes_csv": out_dir / "graph_nodes.csv",
             "graphml": out_dir / "transaction_graph.graphml"}
    edges.to_csv(paths["edges_csv"], index=False)
    nodes.to_csv(paths["nodes_csv"], index=False)
    nx.write_graphml(g, paths["graphml"])
    return paths


def save_stats(stats: dict, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    return path
