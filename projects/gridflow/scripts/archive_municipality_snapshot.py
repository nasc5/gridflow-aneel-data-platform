from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

KEYS = ["reference_month", "state", "municipality"]
OUTPUT_COLUMNS = [
    "reference_month",
    "state",
    "municipality",
    "stock_projects",
    "capacity_stock_kw",
    "source_sha256",
    "retrieved_at_utc",
]


def archive_snapshot(
    input_path: str | Path,
    output_path: str | Path,
    manifest_path: str | Path,
) -> dict:
    source = pd.read_csv(
        input_path,
        usecols=[
            "reference_month",
            "state",
            "municipality",
            "project_id",
            "capacity_kw",
        ],
        dtype={"state": "string", "municipality": "string", "project_id": "string"},
    )
    source["reference_month"] = (
        pd.to_datetime(source["reference_month"], errors="coerce")
        .dt.to_period("M")
        .dt.to_timestamp()
    )
    source["capacity_kw"] = pd.to_numeric(source["capacity_kw"], errors="coerce")
    source["state"] = source["state"].str.strip()
    source["municipality"] = source["municipality"].str.strip()
    source["project_id"] = source["project_id"].str.strip()
    source = source.dropna(
        subset=["reference_month", "state", "municipality", "project_id", "capacity_kw"]
    )
    source = source[
        source["state"].ne("")
        & source["municipality"].ne("")
        & source["project_id"].ne("")
        & source["capacity_kw"].ge(0)
    ]
    if source.empty:
        raise ValueError("No valid ANEEL records available for monthly aggregation.")

    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    snapshot = (
        source.groupby(KEYS, as_index=False)
        .agg(
            stock_projects=("project_id", "nunique"),
            capacity_stock_kw=("capacity_kw", "sum"),
        )
    )
    snapshot["source_sha256"] = manifest["sha256"]
    snapshot["retrieved_at_utc"] = manifest["retrieved_at_utc"]
    snapshot["reference_month"] = snapshot["reference_month"].dt.strftime("%Y-%m-%d")
    snapshot = snapshot[OUTPUT_COLUMNS]

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        previous = pd.read_csv(
            output, dtype={"state": "string", "municipality": "string"}
        )
        previous_hashes = (
            previous.groupby("reference_month")["source_sha256"].first().to_dict()
        )
        changed_months = {
            month
            for month in snapshot["reference_month"].unique()
            if previous_hashes.get(month)
            != snapshot.loc[
                snapshot["reference_month"].eq(month), "source_sha256"
            ].iloc[0]
        }
        if changed_months:
            previous = previous.loc[
                ~previous["reference_month"].isin(changed_months)
            ]
            new_rows = snapshot.loc[
                snapshot["reference_month"].isin(changed_months)
            ]
            combined = pd.concat([previous, new_rows], ignore_index=True)
        else:
            combined = previous
    else:
        combined = snapshot

    combined["reference_month"] = pd.to_datetime(
        combined["reference_month"], errors="coerce"
    ).dt.strftime("%Y-%m-%d")
    combined = combined.sort_values(KEYS).reset_index(drop=True)
    combined = combined[OUTPUT_COLUMNS]
    combined.to_csv(output, index=False)

    result = {
        "archive_path": str(output),
        "snapshot_reference_month": str(snapshot["reference_month"].iloc[0])[:7],
        "snapshot_reference_months": sorted(
            snapshot["reference_month"].str[:7].unique().tolist()
        ),
        "municipality_snapshot_rows": len(snapshot),
        "archived_months": combined["reference_month"].nunique(),
        "archive_rows": len(combined),
        "source_sha256": manifest["sha256"],
        "personal_identifiers_stored": False,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Append or refresh an aggregated municipality-level ANEEL snapshot."
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument(
        "--output", default="data/history/aneel_municipality_snapshots.csv"
    )
    args = parser.parse_args()
    archive_snapshot(args.input, args.output, args.manifest)
