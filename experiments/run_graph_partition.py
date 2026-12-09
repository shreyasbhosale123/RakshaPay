"""Run account-level graph partitioning on the exported RakshaPay graph."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from src.graph_learning.partition import run_account_partition


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input-dir",
        default="data/processed/paysim_200000_strict_temporal_seed42",
        help="Directory containing graph_edges.csv from the graph stage",
    )
    parser.add_argument("--num-clients", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    edges_path = input_dir / "graph_edges.csv"
    if not edges_path.exists():
        parser.error(f"Could not find {edges_path}. Run the Module 3 graph stage first.")

    print(f"[partition] Reading {edges_path}...")
    edges = pd.read_csv(edges_path)
    summary = run_account_partition(
        edges,
        output_dir=input_dir / "partitions",
        num_clients=args.num_clients,
        seed=args.seed,
    )
    print("[partition] Account-level institution assignment complete:")
    print(json.dumps(summary, indent=2))
    print(f"[partition] Outputs saved to {input_dir / 'partitions'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
