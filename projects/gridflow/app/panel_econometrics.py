"""Two-way fixed-effects panel regression with municipality-clustered inference.

This implementation is intentionally small and transparent. It is a
within-sample association model, not a causal identification strategy.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import norm


def two_way_fixed_effects(
    frame: pd.DataFrame,
    *,
    entity_col: str,
    time_col: str,
    outcome_col: str,
    regressors: list[str],
    cluster_col: str | None = None,
) -> dict[str, Any]:
    """Estimate OLS with entity and time fixed effects and clustered SEs.

    The covariance uses a one-way cluster-robust sandwich estimator with a
    finite-sample correction. At least two clusters are required. Regressors
    must vary after absorbing fixed effects; collinear columns are rejected.
    """
    if not regressors or len(set(regressors)) != len(regressors):
        raise ValueError("Provide a non-empty list of unique regressors")
    cluster_col = cluster_col or entity_col
    required = {entity_col, time_col, outcome_col, cluster_col, *regressors}
    missing = sorted(required.difference(frame.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    data = frame[list(required)].copy()
    for col in [outcome_col, *regressors]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    data = data.dropna().reset_index(drop=True)
    if len(data) <= len(regressors) + 2:
        raise ValueError("Insufficient complete observations")
    if data[entity_col].nunique() < 2 or data[time_col].nunique() < 2:
        raise ValueError("At least two entities and two time periods are required")

    entity_dummies = pd.get_dummies(data[entity_col], prefix="entity", drop_first=True, dtype=float)
    time_dummies = pd.get_dummies(data[time_col], prefix="time", drop_first=True, dtype=float)
    x_frame = pd.concat([
        pd.Series(1.0, index=data.index, name="intercept"),
        data[regressors].astype(float),
        entity_dummies, time_dummies,
    ], axis=1)
    x = x_frame.to_numpy(dtype=float)
    y = data[outcome_col].to_numpy(dtype=float)
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank < x.shape[1]:
        raise ValueError("Design matrix is rank deficient; inspect collinearity and panel structure")
    residual = y - x @ beta
    bread = np.linalg.inv(x.T @ x)
    scores = x * residual[:, None]
    groups = data[cluster_col].to_numpy()
    unique_groups = pd.unique(groups)
    n, k, g = len(data), x.shape[1], len(unique_groups)
    if g < 2:
        raise ValueError("At least two clusters are required")
    meat = np.zeros((k, k), dtype=float)
    for group in unique_groups:
        summed = scores[groups == group].sum(axis=0)
        meat += np.outer(summed, summed)
    correction = (g / (g - 1)) * ((n - 1) / (n - k)) if n > k else 1.0
    covariance = correction * bread @ meat @ bread
    standard_errors = np.sqrt(np.maximum(np.diag(covariance), 0.0))
    rows = {}
    for index, name in enumerate(x_frame.columns):
        if name == "intercept" or name.startswith(("entity_", "time_")):
            continue
        se = float(standard_errors[index])
        statistic = float(beta[index] / se) if se > 0 else float("inf")
        rows[name] = {
            "coefficient": float(beta[index]),
            "clustered_standard_error": se,
            "z_statistic": statistic,
            "p_value_normal_approx": float(2 * norm.sf(abs(statistic))),
        }
    return {
        "n_observations": n,
        "n_entities": int(data[entity_col].nunique()),
        "n_periods": int(data[time_col].nunique()),
        "n_clusters": g,
        "r_squared": float(1 - (residual @ residual) / np.sum((y - y.mean()) ** 2)) if np.sum((y-y.mean())**2) > 0 else None,
        "coefficients": rows,
        "fixed_effects": {"entity": entity_col, "time": time_col},
        "clustered_by": cluster_col,
        "covariance": "one-way cluster-robust sandwich with finite-sample correction",
        "warning": "Associational estimate only. Cluster asymptotics can be unreliable with few clusters; this is not causal evidence.",
    }
