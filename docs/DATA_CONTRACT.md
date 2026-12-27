# Data contract and quality gates

## Grain
One record per `project_id` and `reference_month`. The reference month represents a published snapshot, not an original connection timestamp.

## Required canonical fields
- `project_id`: stable source identifier.
- `reference_month`: first day of the represented month.
- `capacity_kw`: non-negative numeric capacity.
- `municipality`, `state`: geographic keys.

## Quality gates
Reject missing required columns; report null/invalid rows; deduplicate at project-month grain; preserve the raw source and checksum; compare schema changes before applying transformations.

## Future platform evolution
A mature deployment can add object-storage Bronze/Silver/Gold zones, Apache Iceberg or Delta Lake for versioned tables, orchestration with Dagster/Airflow, dbt tests, Great Expectations/Soda checks, and catalog/lineage integration. Select components only when scale and operational ownership justify them.
