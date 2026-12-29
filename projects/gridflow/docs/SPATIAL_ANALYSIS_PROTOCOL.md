# Spatial statistical analysis protocol

## Objective

This module supports exploratory spatial analysis of municipality-level
indicators derived from ANEEL distributed-generation snapshots. It requires
coordinates from a separately documented geographic reference source; it does
not infer coordinates from municipality names.

## Geographic data and spatial weights

Document the coordinate reference system, source, version, extraction date,
municipality code and join coverage. Prefer official municipal codes over
name-only joins. For longitude/latitude, project coordinates to an appropriate
metric CRS before Euclidean nearest-neighbor analysis. The current utility
accepts numeric coordinates and builds a symmetrized k-nearest-neighbor graph
with row-standardized weights. Sensitivity to k and alternative contiguity
weights must be reported.

## Global and local spatial autocorrelation

Global Moran's I is calculated as n/S0 times z'Wz divided by z'z. A
randomization reference distribution provides a two-sided permutation
p-value. Local Moran statistics identify descriptive high-high, low-low,
high-low and low-high quadrants. Local p-values are adjusted with
Benjamini-Hochberg; exploratory maps must distinguish raw from adjusted
significance and acknowledge multiple testing and spatial dependence.

Permutation results depend on the weights matrix, sample, missing-data
treatment and random seed. They are not causal evidence. Report sensitivity
across reasonable neighborhood definitions and permutation counts.

## Concentration

The Herfindahl-Hirschman Index is the sum of squared group shares. It is
reported on 0-1 and 0-10,000 scales, with a normalized value for comparisons
across different numbers of groups. Define the measured quantity and unit
(capacity kW, project count, or another variable) before interpretation.
Capacity concentration is not equivalent to household access, generation,
consumption or market power.

## Panel and causal extensions

A future panel analysis should use municipality and time identifiers, inspect
unbalancedness and missing periods, and distinguish within-municipality from
between-municipality variation. Two-way fixed effects may be a descriptive
starting point, but clustered inference, spatial dependence, staggered
treatment timing and confounding require explicit design choices. Do not
interpret associations as causal effects without a defensible identification
strategy.

## ANEEL interpretation boundary

AnmPeriodoReferencia is a snapshot reference month, not the original
connection date. Differences between snapshots represent net changes in the
observed stock and may include revisions, corrections or removals. Do not
automatically call these differences new installations. The dataset does not
directly measure electricity generation, consumption, bills, household income
or solar irradiation. Synthetic test fixtures are not empirical observations.
