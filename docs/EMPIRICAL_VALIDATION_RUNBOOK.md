# Empirical validation runbook : GridFlow

## Status and data boundary

No official ANEEL dataset is committed in this repository. The included fixtures are synthetic. Real-data validation must be run against a freshly retrieved, documented public source snapshot.

## Execution protocol

1. Review the configured ANEEL/CKAN source and its current terms and schema.
2. Run `python projects/gridflow/scripts/fetch_aneel.py`, then `python projects/gridflow/scripts/build_dataset.py` in a local Python 3.11+ environment.
3. Preserve the downloaded raw snapshot. Record retrieval time, source URL, file size, schema/version and SHA-256 fingerprint before transformation.
4. Check row counts, duplicate keys, missingness, geographic identifiers, reference-month consistency and changes in source schema.
5. For panel/econometric analyses, document unit and time identifiers, panel balance, missing-period handling, fixed effects and cluster definition. Do not interpret fixed-effects associations as causal without a defensible identification design.
6. For spatial analyses, document coordinate/geography source, CRS, contiguity/distance rule, islands, disconnected components and sensitivity to alternative spatial weights.
7. Run all model comparisons on identical sample definitions and folds. Record exclusions and failed specifications.
8. Store results using the v1.0 benchmark manifest helper and preserve raw/curated fingerprints separately.

## Acceptance and reporting

Publish descriptive coverage and data-quality tables before inferential results. Include sensitivity to sample window, cluster definition and spatial weights. Do not publish municipality-level conclusions from synthetic fixtures.

No official ANEEL data were downloaded or analyzed by this repository change.
