# Municipality panel econometrics protocol

## Model

The utility estimates a linear model with municipality and time fixed effects.
The coefficient is identified from within-municipality variation after
controlling for common period effects. Standard errors use a one-way
municipality-clustered sandwich estimator with a finite-sample correction.

## Data preparation

Use official municipality codes, not names alone. Document the geographic
crosswalk, panel grain, reference-month definition, missing periods, entry and
exit, revisions and the unit of each outcome. Check that regressors vary within
municipalities over time. Do not treat snapshot differences as new connections
without a separate validation of additions, removals and revisions.

## Inference limits

Cluster-robust asymptotics can be unreliable with few municipalities. The
normal approximation in this implementation should be treated cautiously;
consider wild cluster bootstrap or small-sample methods for a formal study.
Inspect leverage, residual heteroskedasticity, serial correlation and spatial
dependence. The model does not automatically address spatially correlated
errors, dynamic panel bias, endogeneity or time-varying confounding.

## Causal interpretation

Two-way fixed effects alone do not establish causality. A causal design needs
a clearly defined treatment, comparison group, timing, identifying assumptions
and diagnostics such as pre-trends where applicable. Avoid causal language
unless the design supports it. Capacity installed is not equivalent to
generation, consumption, household access or market power.
