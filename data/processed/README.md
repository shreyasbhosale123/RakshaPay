# data/processed - generated files (NOT committed to Git)

The pipeline writes derived data here, e.g. exported transaction graphs:
`data/processed/<run_name>/graph_edges.csv`, `graph_nodes.csv`, `transaction_graph.graphml`.

These files can always be regenerated with `python -m experiments.run_phase1 graph ...`,
and `.gitignore` excludes everything in this folder except this README.
