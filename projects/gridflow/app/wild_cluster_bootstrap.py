"""Restricted wild-cluster bootstrap inference for linear panel models."""
from __future__ import annotations

import math
from typing import Any

import numpy as np


def _cluster_ols(
    design: np.ndarray, outcome: np.ndarray, clusters: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n, k = design.shape
    groups = np.unique(clusters)
    if len(groups) < 2 or n <= k:
        raise ValueError(
            "Need more observations than regressors and at least two clusters"
        )
    beta, _, rank, _ = np.linalg.lstsq(design, outcome, rcond=None)
    if rank != k:
        raise ValueError("Design matrix must have full column rank")
    residual = outcome - design @ beta
    bread = np.linalg.inv(design.T @ design)
    scores = design * residual[:, None]
    meat = np.zeros((k, k), dtype=float)
    for group in groups:
        score = scores[clusters == group].sum(axis=0)
        meat += np.outer(score, score)
    correction = (len(groups) / (len(groups) - 1)) * ((n - 1) / (n - k))
    covariance = correction * bread @ meat @ bread
    standard_errors = np.sqrt(np.maximum(np.diag(covariance), 0.0))
    return beta, standard_errors, residual


def wild_cluster_bootstrap_test(
    outcome: Any,
    design: Any,
    clusters: Any,
    *,
    coefficient_index: int,
    null_value: float = 0.0,
    resamples: int = 1999,
    seed: int = 42,
    minimum_clusters: int = 6,
) -> dict[str, Any]:
    """Test one linear-regression coefficient using restricted Rademacher WCB.

    The null-restricted model is refitted without the tested regressor. Each
    bootstrap draw applies one Rademacher weight to every observation in a
    cluster, preserving within-cluster dependence. Include an intercept in
    design when required by the specification. This is not a substitute for
    a credible identification strategy or adequate independent clusters.
    """
    y = np.asarray(outcome, dtype=float).reshape(-1)
    x = np.asarray(design, dtype=float)
    group = np.asarray(clusters).reshape(-1)
    if x.ndim != 2 or x.shape[0] != y.size or group.size != y.size:
        raise ValueError("design, outcome and clusters must have matching rows")
    if y.size <= x.shape[1] or x.shape[1] < 2:
        raise ValueError("Insufficient observations or regressors")
    if not (np.isfinite(y).all() and np.isfinite(x).all()):
        raise ValueError("outcome and design must contain finite values")
    if any(value is None for value in group):
        raise ValueError("cluster identifiers cannot be missing")
    unique_groups = np.unique(group)
    if isinstance(minimum_clusters, bool) or not isinstance(minimum_clusters, int):
        raise TypeError("minimum_clusters must be an integer")
    if minimum_clusters < 2:
        raise ValueError("minimum_clusters must be at least 2")
    if len(unique_groups) < minimum_clusters:
        raise ValueError(
            f"At least {minimum_clusters} independent clusters are required"
        )
    if isinstance(coefficient_index, bool) or not isinstance(coefficient_index, int):
        raise TypeError("coefficient_index must be an integer")
    if not 0 <= coefficient_index < x.shape[1]:
        raise ValueError("coefficient_index is outside the design matrix")
    if isinstance(null_value, bool) or not isinstance(null_value, (int, float)):
        raise TypeError("null_value must be numeric")
    if not math.isfinite(null_value):
        raise ValueError("null_value must be finite")
    if isinstance(resamples, bool) or not isinstance(resamples, int):
        raise TypeError("resamples must be an integer")
    if resamples < 999:
        raise ValueError("resamples must be at least 999")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an integer")

    beta, standard_errors, _ = _cluster_ols(x, y, group)
    observed_se = float(standard_errors[coefficient_index])
    if observed_se <= 0 or not math.isfinite(observed_se):
        raise ValueError("Observed cluster-robust standard error is undefined")
    observed_t = float((beta[coefficient_index] - null_value) / observed_se)

    restricted_design = np.delete(x, coefficient_index, axis=1)
    restricted_beta, _, rank, _ = np.linalg.lstsq(
        restricted_design, y - x[:, coefficient_index] * null_value, rcond=None
    )
    if rank != restricted_design.shape[1]:
        raise ValueError("Null-restricted design matrix is rank deficient")
    fitted_null = (
        restricted_design @ restricted_beta
        + x[:, coefficient_index] * null_value
    )
    restricted_residual = y - fitted_null
    rng = np.random.default_rng(seed)
    extreme = 0
    valid = 0
    for _ in range(resamples):
        weights = rng.choice(np.array([-1.0, 1.0]), size=len(unique_groups))
        weight_by_cluster = dict(
            zip(unique_groups.tolist(), weights.tolist(), strict=True)
        )
        bootstrap_y = fitted_null + restricted_residual * np.array(
            [weight_by_cluster[value] for value in group]
        )
        try:
            draw_beta, draw_se, _ = _cluster_ols(x, bootstrap_y, group)
        except (ValueError, np.linalg.LinAlgError):
            continue
        se = float(draw_se[coefficient_index])
        if se <= 0 or not math.isfinite(se):
            continue
        statistic = float((draw_beta[coefficient_index] - null_value) / se)
        valid += 1
        extreme += int(abs(statistic) >= abs(observed_t))

    if valid < max(100, math.ceil(0.9 * resamples)):
        raise ValueError(
            "Too many invalid bootstrap draws; inspect model specification"
        )
    return {
        "coefficient_index": coefficient_index,
        "estimate": float(beta[coefficient_index]),
        "null_value": float(null_value),
        "cluster_robust_standard_error": observed_se,
        "observed_t_statistic": observed_t,
        "p_value_two_sided": (extreme + 1) / (valid + 1),
        "resamples_requested": resamples,
        "valid_resamples": valid,
        "n_observations": int(y.size),
        "n_clusters": int(len(unique_groups)),
        "seed": seed,
        "bootstrap": "restricted_rademacher_wild_cluster",
        "warning": (
            "Finite-cluster bootstrap inference can remain unreliable with very "
            "few clusters, high leverage, few treated clusters or misspecified "
            "dependence. It does not establish causal identification."
        ),
    }
