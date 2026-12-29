# Scientific Validation Gates for Spatial and Panel Analysis

## Purpose

This protocol separates data-quality checks, spatial-statistical diagnostics and associational estimates. Passing unit tests does not establish that geographic conclusions are valid.

## Data and geography contract

- Preserve source, extraction date, reference month, codebook and raw-file hash.
- Distinguish snapshot/reference month from actual connection or event date.
- Validate municipality identifiers, duplicates, units, missingness, revisions and impossible values.
- Document coordinate source, geographic vintage and CRS. Use a suitable projected CRS for distance-based weights.
- Do not infer generation, consumption or causal impact from installed capacity or stock variation alone.

## Spatial validation

1. Predeclare the spatial weights design (contiguity, k-nearest neighbors or distance band), symmetrization and row standardization.
2. Test sensitivity to plausible neighbor counts and weights definitions.
3. Use permutation inference with a recorded seed and adequate permutations; adjust families of local tests for multiplicity.
4. Report global and local statistics separately, including isolated units and islands.
5. Assess whether clusters persist across weights specifications and geographic vintages.

## Panel/econometric validation

- Define the unit, time index, outcome, treatment/exposure and estimand before fitting.
- Check panel balance, duplicate unit-periods, missingness, outliers and temporal coverage.
- Compare pooled and fixed-effects specifications where substantively meaningful.
- Cluster standard errors at the level implied by dependence; disclose few-cluster limitations.
- Test sensitivity to time effects, trends, sample restrictions, influential units and alternative transformations.
- Treat estimates as associational unless identification assumptions and a defensible design support causal interpretation.

## Stress scenarios

Include missing municipalities, boundary/vintage changes, influential large units, alternative spatial weights, temporal windows, zero-heavy outcomes and revisions to source snapshots. Simulated data test implementation, not empirical claims.

## Acceptance gates

A result is ready for human review only when provenance, geographic compatibility, weights specification, multiplicity handling, model specification and sensitivity results are reproducible. No automated causal label or policy recommendation is permitted.

## Required report

Record source/hash, extraction and reference dates, geographic vintage, CRS, unit of analysis, weights construction, permutations/seed, multiplicity method, model formula, fixed effects, clustering level, sample exclusions, sensitivity results and limitations.
