# GridFlow — ANEEL Distributed Generation Data Platform

[**Open the live interactive demo**](https://nasc5.github.io/gridflow-aneel-data-platform/) · Free GitHub Pages static demonstration.


[![Tests](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/tests.yml) [![Quality and security](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/quality.yml) [![CodeQL](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/nasc5/gridflow-aneel-data-platform/actions/workflows/codeql.yml)

A reproducible data-engineering pipeline designed around public Brazilian distributed-generation data. The project demonstrates ingestion, normalization, historical snapshots, analytical outputs and optional S3 publishing.

## Pipeline
1. Retrieve the public ANEEL dataset using the documented source configuration.
2. Preserve reference-month snapshots instead of treating a monthly snapshot as an installation date.
3. Normalize fields and build a curated analytical dataset.
4. Expose aggregate indicators through a FastAPI service.
5. Optionally publish curated outputs to S3 when AWS credentials are configured.

## Run locally
Use Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest -q
```

Prepare the local database before starting the API:

```bash
python projects/gridflow/scripts/fetch_aneel.py
python projects/gridflow/scripts/build_dataset.py
docker compose up --build
```

The Compose service exposes the API on 127.0.0.1:8012. The pipeline runs separately and writes its database under projects/gridflow/data. See `projects/gridflow/README.md` for the data dictionary and manual execution details.

## Data integrity
Included sample data are synthetic fixtures for reproducible tests and must not be interpreted as official ANEEL observations. Real-data runs must record source URL, retrieval date, schema, checksum and transformation version. No AWS deployment is claimed.

**Author:** Teresa Nascimento · Python · ETL · SQL · AWS · Energy Analytics


## Automated real-data execution

The workflow `.github/workflows/aneel-real-data.yml` downloads the general
ANEEL MMGD resource from the public CKAN catalog (preferring Parquet, then ZIP
or CSV), records the retrieval timestamp, source URL, byte count and SHA-256,
normalizes the source and validates the resulting dataset. It then checks out
SolarScope and runs its empirical profile against the real normalized data.

The workflow runs weekly on Mondays at 05:00 Brasília time and can also be
started manually from GitHub Actions. It stores a compact monthly history at
`data/history/aneel_municipality_snapshots.csv`, aggregated by municipality,
with project counts, installed capacity, source hash and retrieval timestamp.
It never stores project identifiers or personal identifiers in this archive,
and it replaces a month's snapshot only when the source file changes. This
small archive enables future temporal validation without committing the
112 MB source file.

Reproducible outputs are also uploaded as a 14-day Actions artifact. The
workflow uses GitHub-hosted Actions only and does not require AWS, paid APIs
or external credentials.


Latest real-data baseline: [December 2026 empirical report](docs/real-data-baseline-2026-12.md).  
Persistent aggregate history: [municipality-month snapshot archive](data/history/aneel_municipality_snapshots.csv).
