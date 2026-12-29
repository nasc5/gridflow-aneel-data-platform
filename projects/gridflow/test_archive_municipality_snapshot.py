import json

import pandas as pd

from projects.gridflow.scripts.archive_municipality_snapshot import archive_snapshot


def test_archive_creates_compact_municipality_month_snapshot(tmp_path):
    source = tmp_path / "source.csv"
    manifest = tmp_path / "manifest.json"
    output = tmp_path / "history" / "snapshots.csv"

    pd.DataFrame(
        {
            "reference_month": ["2026-12-01", "2026-12-01", "2026-12-01"],
            "state": ["PB", "PB", "PE"],
            "municipality": ["Joao Pessoa", "Joao Pessoa", "Recife"],
            "project_id": ["a", "b", "c"],
            "capacity_kw": [10.0, 20.0, 30.0],
        }
    ).to_csv(source, index=False)
    manifest.write_text(
        json.dumps(
            {
                "sha256": "abc123",
                "retrieved_at_utc": "2026-12-29T00:00:00+00:00",
            }
        ),
        encoding="utf-8",
    )

    report = archive_snapshot(source, output, manifest)
    archived = pd.read_csv(output)

    assert report["municipality_snapshot_rows"] == 2
    assert report["archived_months"] == 1
    assert "project_id" not in archived.columns
    assert archived.loc[archived["municipality"] == "Joao Pessoa", "stock_projects"].iloc[0] == 2
    assert archived.loc[archived["municipality"] == "Joao Pessoa", "capacity_stock_kw"].iloc[0] == 30.0


def test_archive_refreshes_same_month_instead_of_duplicating(tmp_path):
    source = tmp_path / "source.csv"
    manifest = tmp_path / "manifest.json"
    output = tmp_path / "snapshots.csv"

    manifest.write_text(
        json.dumps(
            {
                "sha256": "first",
                "retrieved_at_utc": "2026-12-01T00:00:00+00:00",
            }
        ),
        encoding="utf-8",
    )
    pd.DataFrame(
        {
            "reference_month": ["2026-12-01"],
            "state": ["PB"],
            "municipality": ["Joao Pessoa"],
            "project_id": ["a"],
            "capacity_kw": [10.0],
        }
    ).to_csv(source, index=False)
    archive_snapshot(source, output, manifest)

    manifest.write_text(
        json.dumps(
            {
                "sha256": "second",
                "retrieved_at_utc": "2026-12-15T00:00:00+00:00",
            }
        ),
        encoding="utf-8",
    )
    pd.DataFrame(
        {
            "reference_month": ["2026-12-01", "2026-12-01"],
            "state": ["PB", "PB"],
            "municipality": ["Joao Pessoa", "Joao Pessoa"],
            "project_id": ["a", "b"],
            "capacity_kw": [10.0, 15.0],
        }
    ).to_csv(source, index=False)
    report = archive_snapshot(source, output, manifest)
    archived = pd.read_csv(output)

    assert report["archived_months"] == 1
    assert len(archived) == 1
    assert archived.loc[0, "stock_projects"] == 2
    assert archived.loc[0, "capacity_stock_kw"] == 25.0
    assert archived.loc[0, "source_sha256"] == "second"
