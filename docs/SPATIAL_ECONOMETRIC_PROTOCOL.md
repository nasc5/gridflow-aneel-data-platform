# Spatial and Panel Econometric Analysis Protocol

## Purpose and scope

This protocol specifies the assumptions and reporting requirements for analyses of public distributed-generation (GD) data. It does not certify that any particular spatial or causal result has been established.

## 1. Snapshot semantics and provenance

Preserve the source reference month separately from retrieval timestamp and any genuine connection/installation date. A change between two snapshots is a net stock difference and may reflect new records, corrections, removals, reclassification or source revisions. Do not automatically describe it as new installations.

For every raw snapshot, retain source URL, retrieval timestamp, checksum, schema/version, row count and transformation commit. Keep raw inputs immutable and make transformations reproducible.

## 2. Data quality and units

Document geographic identifiers, missingness, duplicate rules, technology and consumer classifications, capacity units and aggregation rules. Validate joins against official geographic codes. Installed capacity is not electricity generation or consumption; do not use these terms interchangeably.

Do not publish municipality-level maps unless geographic coordinates or validated boundary geometries are available and their provenance is documented.

## 3. Concentration and inequality

For HHI, define the market/territorial unit, category shares and denominator. State whether the index is reported on a 0-1 or 0-10,000 scale. Handle zero totals explicitly and do not calculate shares from negative or invalid capacity values.

Where useful, complement HHI with concentration ratios or distributional summaries. These describe concentration, not its causes.

## 4. Spatial weights and spatial autocorrelation

Document the spatial weights matrix (contiguity, distance or k-nearest neighbours), row-standardization, islands, disconnected components and treatment of missing municipalities. The weights matrix must match the ordering of observations.

For global Moran's I, report the variable transformation, weights definition, permutation count, random seed, null hypothesis and p-value method. For local Moran/LISA, report local statistic, quadrant/classification rule, permutation inference and multiple-testing correction. Apply a stated correction such as Benjamini-Hochberg across the declared family of local tests. A significant local statistic is evidence of spatial association under the specified weights, not a causal mechanism.

## 5. Panel and fixed-effects models

State the panel unit and time index, outcome, explanatory variables, fixed effects, omitted reference categories and sample restrictions. Explain the source of identifying variation after fixed effects. Cluster standard errors at a level justified by the dependence structure and number of clusters; few clusters require additional caution and potentially alternative inference.

Do not interpret fixed-effects coefficients causally without a defensible identification strategy, timing assumptions and discussion of confounding, reverse causality and measurement error.

## 6. Robustness and structural change

Compare alternative defensible spatial weights, specifications and sample definitions. Report sensitivity to influential observations and missing-data treatment. Structural-break tests require a stated candidate break/design and adequate observations on both sides. Avoid searching many break dates and reporting only the most favorable result.

## 7. Minimum reporting checklist

- Snapshot reference month versus retrieval date clearly distinguished.
- Source provenance, checksum and schema recorded.
- Geographic identifiers and spatial weights validated.
- Capacity units and aggregation denominators explicit.
- Global/local spatial inference and multiplicity treatment documented.
- Panel specification and standard-error clustering justified.
- Robustness, limitations and non-causal interpretation stated.
- Synthetic fixtures clearly separated from official observations.

## Interpretation limits

Spatial clustering does not prove spillovers or causal diffusion. Snapshot differences do not by themselves measure gross installations. Conclusions must remain within the coverage and semantics of the source data.

## 8. Sensitivity to spatial weights

A k-nearest-neighbor graph is a modelling choice, not a neutral representation of geography. Repeat global Moran and local Moran/LISA calculations over a pre-specified, substantively plausible set of k values. Keep the coordinate reference, observations, variable definition, permutation count, random seed and multiple-testing family fixed across specifications.

The `moran_weights_sensitivity` utility reports, for each k, global Moran's I and its permutation p-value, the number/fraction of BH-significant local locations, and pairwise local-quadrant agreement and Jaccard overlap of significant-location sets. These pairwise measures are descriptive stability diagnostics, not additional hypothesis tests.

Choose the primary weights specification on substantive grounds before interpreting results. Report all sensitivity specifications, including those that weaken or reverse the apparent pattern. A high agreement score does not prove that the chosen graph is geographically correct; low agreement indicates that local conclusions are sensitive to the weights choice. The analysis uses Euclidean distances on supplied coordinates, so coordinates must share a suitable projected coordinate reference system; raw longitude/latitude degrees should not be treated as planar distances without justification.
