"""Dataset summary report (JSON + Markdown) for the raw and cleaned data."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.preprocessing.schema import FRAUD_TYPES, PAYSIM_COLUMNS


def summarise_dataset(raw: pd.DataFrame, clean: pd.DataFrame, clean_log: dict, source: str) -> dict:
    """Collect the facts needed to judge data quality and graph suitability."""
    fraud = clean["isFraud"] == 1
    by_type = (
        clean.groupby("type")["isFraud"].agg(rows="count", fraud="sum").reset_index().to_dict(orient="records")
    )
    flagged = clean["isFlaggedFraud"] == 1
    orig_counts = clean["nameOrig"].value_counts()
    dest_counts = clean["nameDest"].value_counts()
    accounts = set(clean["nameOrig"]) | set(clean["nameDest"])
    return {
        "source": source,
        "raw_rows": int(len(raw)),
        "missing_values_per_column": {c: int(raw[c].isna().sum()) for c in PAYSIM_COLUMNS},
        "duplicate_rows_raw": int(raw.duplicated().sum()),
        "cleaning_log": clean_log,
        "clean_rows": int(len(clean)),
        "fraud_rows": int(fraud.sum()),
        "fraud_rate": float(fraud.mean()) if len(clean) else 0.0,
        "imbalance_ratio_legit_per_fraud": float((~fraud).sum() / max(fraud.sum(), 1)),
        "rows_and_fraud_by_type": [{k: (int(v) if k != "type" else v) for k, v in r.items()} for r in by_type],
        "fraud_outside_TRANSFER_CASH_OUT": int((fraud & ~clean["type"].isin(FRAUD_TYPES)).sum()),
        "isFlaggedFraud_rows": int(flagged.sum()),
        "isFlaggedFraud_true_positives": int((flagged & fraud).sum()),
        "isFlaggedFraud_recall": float((flagged & fraud).sum() / max(fraud.sum(), 1)),
        "fraud_to_merchant_rows": int((fraud & clean["nameDest"].astype(str).str.startswith("M")).sum()),
        "fraud_where_sender_drained_to_zero": int((fraud & (clean["newbalanceOrig"] == 0)).sum()),
        "unique_senders": int(orig_counts.size),
        "senders_with_one_transaction_pct": float((orig_counts == 1).mean() * 100),
        "unique_receivers": int(dest_counts.size),
        "unique_accounts": int(len(accounts)),
        "accounts_both_sender_and_receiver": int(len(set(clean["nameOrig"]) & set(clean["nameDest"]))),
        "max_receiver_in_degree": int(dest_counts.max()) if len(dest_counts) else 0,
        "step_range": [int(clean["step"].min()), int(clean["step"].max())] if len(clean) else [],
        "amount_describe": {k: float(v) for k, v in clean["amount"].describe().items()},
    }


def write_dataset_report(summary: dict, out_dir: Path, is_fixture: bool) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "dataset_summary.json"
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    banner = "> **SYNTHETIC FIXTURE - NOT REAL DATA.** Numbers below describe the test fixture only.\n\n" if is_fixture else ""
    lines = [
        "# Dataset summary report\n", banner,
        f"- Source: `{summary['source']}`",
        f"- Raw rows loaded: {summary['raw_rows']:,}; after cleaning: {summary['clean_rows']:,}",
        f"- Duplicate rows (raw): {summary['duplicate_rows_raw']}",
        f"- Missing values per column: {summary['missing_values_per_column']}",
        f"- Cleaning log: {summary['cleaning_log']}",
        f"- Fraud rows: {summary['fraud_rows']:,} ({summary['fraud_rate']*100:.3f}%); "
        f"about {summary['imbalance_ratio_legit_per_fraud']:.0f} legitimate rows per fraud row",
        f"- Fraud outside TRANSFER/CASH_OUT: {summary['fraud_outside_TRANSFER_CASH_OUT']}",
        f"- Fraud sent to merchants: {summary['fraud_to_merchant_rows']}",
        f"- isFlaggedFraud rows: {summary['isFlaggedFraud_rows']} (recall of that rule: {summary['isFlaggedFraud_recall']*100:.2f}%)",
        f"- Unique senders: {summary['unique_senders']:,} ({summary['senders_with_one_transaction_pct']:.1f}% appear once)",
        f"- Unique receivers: {summary['unique_receivers']:,}; max receiver in-degree {summary['max_receiver_in_degree']}",
        f"- Accounts that are both sender and receiver: {summary['accounts_both_sender_and_receiver']:,}",
        f"- Step range: {summary['step_range']}",
        "\n## Rows and fraud by type\n",
        "| type | rows | fraud |", "|---|---:|---:|",
    ]
    lines += [f"| {r['type']} | {r['rows']:,} | {r['fraud']:,} |" for r in summary["rows_and_fraud_by_type"]]
    md_path = out_dir / "dataset_summary.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return json_path, md_path
