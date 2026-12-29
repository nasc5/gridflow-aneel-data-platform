# GridFlow — ANEEL Distributed Generation Data Platform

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
