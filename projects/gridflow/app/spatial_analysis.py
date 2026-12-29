"""Spatial statistics for municipality-level distributed-generation indicators.

Coordinates must be supplied from a documented geographic reference source.
The module never geocodes municipality names or invents coordinates.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def _spatial_weights(coordinates: Any, k_neighbors: int) -> np.ndarray:
    coords = np.asarray(coordinates, dtype=float)
    if coords.ndim != 2 or coords.shape[1] != 2 or coords.shape[0] < 3:
        raise ValueError("coordinates must be an n x 2 array with n >= 3")
    if not np.isfinite(coords).all():
        raise ValueError("coordinates must be finite")
    n = coords.shape[0]
    if not 1 <= k_neighbors < n:
        raise ValueError("k_neighbors must be between 1 and n-1")
    distances = np.sqrt(((coords[:, None, :] - coords[None, :, :]) ** 2).sum(axis=2))
    np.fill_diagonal(distances, np.inf)
    nearest = np.argpartition(distances, kth=k_neighbors - 1, axis=1)[:, :k_neighbors]
    weights = np.zeros((n, n), dtype=float)
    weights[np.arange(n)[:, None], nearest] = 1.0
    # Symmetrize the graph, then row-standardize.
    weights = np.maximum(weights, weights.T)
    row_sums = weights.sum(axis=1)
    return weights / row_sums[:, None]


def morans_i(
    values: Any,
    coordinates: Any,
    *,
    k_neighbors: int = 4,
    permutations: int = 999,
    random_state: int = 42,
) -> dict[str, float | int]:
    """Global Moran's I with a two-sided randomization test."""
    x = np.asarray(values, dtype=float).reshape(-1)
    w = _spatial_weights(coordinates, k_neighbors)
    if x.size != w.shape[0] or not np.isfinite(x).all():
        raise ValueError("values must be finite and match the coordinate count")
    if isinstance(permutations, bool) or not isinstance(permutations, int) or permutations < 99:
        raise ValueError("permutations must be >= 99")
    z = x - x.mean()
    denominator = float(np.dot(z, z))
    if denominator <= np.finfo(float).eps:
        raise ValueError("Moran's I is undefined for a constant variable")
    n = x.size
    observed = float(n / w.sum() * (z @ w @ z) / denominator)
    expected = -1.0 / (n - 1)
    rng = np.random.default_rng(random_state)
    simulated = np.empty(permutations, dtype=float)
    for index in range(permutations):
        permuted = rng.permutation(z)
        simulated[index] = float(n / w.sum() * (permuted @ w @ permuted) / denominator)
    p_value = float((1 + np.count_nonzero(np.abs(simulated - expected) >= abs(observed - expected))) / (permutations + 1))
    return {
        "morans_i": observed,
        "expected_i_under_randomization": expected,
        "p_value_two_sided": p_value,
        "permutations": permutations,
        "observations": n,
        "k_neighbors": k_neighbors,
    }


def local_morans_i(
    values: Any,
    coordinates: Any,
    labels: list[str] | None = None,
    *,
    k_neighbors: int = 4,
    permutations: int = 999,
    random_state: int = 42,
) -> pd.DataFrame:
    """Local Moran indicators, permutation p-values and BH-adjusted p-values.

    Cluster labels are descriptive quadrants (high-high, low-low,
    high-low, low-high); significance must be judged using adjusted p-values.
    """
    x = np.asarray(values, dtype=float).reshape(-1)
    w = _spatial_weights(coordinates, k_neighbors)
    n = x.size
    if n != w.shape[0] or not np.isfinite(x).all():
        raise ValueError("values must be finite and match the coordinate count")
    if permutations < 99:
        raise ValueError("permutations must be >= 99")
    if labels is not None and len(labels) != n:
        raise ValueError("labels length must match values")
    z = (x - x.mean()) / x.std(ddof=0)
    if not np.isfinite(z).all():
        raise ValueError("Local Moran's I is undefined for a constant variable")
    lag = w @ z
    observed = z * lag
    rng = np.random.default_rng(random_state)
    p_values = np.empty(n, dtype=float)
    for i in range(n):
        neighbor_indices = np.flatnonzero(w[i])
        neighbor_weights = w[i, neighbor_indices]
        pool = np.delete(z, i)
        simulated = np.empty(permutations, dtype=float)
        for j in range(permutations):
            sampled = rng.choice(pool, size=neighbor_indices.size, replace=False)
            simulated[j] = z[i] * float(np.dot(neighbor_weights, sampled))
        p_values[i] = (1 + np.count_nonzero(np.abs(simulated) >= abs(observed[i]))) / (permutations + 1)

    order = np.argsort(p_values)
    adjusted = np.empty(n, dtype=float)
    running = 1.0
    for rank_index in range(n - 1, -1, -1):
        original_index = order[rank_index]
        running = min(running, p_values[original_index] * n / (rank_index + 1))
        adjusted[original_index] = running

    quadrant = np.where(
        (z >= 0) & (lag >= 0), "high-high",
        np.where((z < 0) & (lag < 0), "low-low",
                 np.where((z >= 0) & (lag < 0), "high-low", "low-high")),
    )
    return pd.DataFrame({
        "label": labels if labels is not None else [str(i) for i in range(n)],
        "standardized_value": z,
        "spatial_lag": lag,
        "local_morans_i": observed,
        "quadrant": quadrant,
        "p_value": p_values,
        "p_value_bh": adjusted,
    })


def concentration_index(
    frame: pd.DataFrame,
    *,
    group_col: str,
    value_col: str,
) -> dict[str, Any]:
    """Calculate HHI and normalized HHI from non-negative group totals."""
    if group_col not in frame or value_col not in frame:
        raise ValueError("group_col and value_col must exist in the input")
    values = pd.to_numeric(frame[value_col], errors="coerce")
    numeric_values = values.to_numpy(dtype=float)
    if values.isna().any() or not np.isfinite(numeric_values).all() or (numeric_values < 0).any():
        raise ValueError("values must be finite, numeric and non-negative")
    totals = frame.assign(_value=values).groupby(group_col, dropna=False)["_value"].sum()
    grand_total = float(totals.sum())
    if grand_total <= 0 or totals.empty:
        raise ValueError("group totals must sum to a positive value")
    shares = totals / grand_total
    hhi = float(np.square(shares).sum())
    groups = len(shares)
    normalized = 0.0 if groups == 1 else float((hhi - 1 / groups) / (1 - 1 / groups))
    return {
        "hhi": hhi,
        "hhi_0_10000": hhi * 10000,
        "normalized_hhi": normalized,
        "groups": groups,
        "total": grand_total,
        "group_shares": shares.sort_values(ascending=False).to_dict(),
    }


def moran_weights_sensitivity(
    values: Any,
    coordinates: Any,
    *,
    k_values: list[int],
    permutations: int = 999,
    random_state: int = 42,
    labels: list[str] | None = None,
    significance_level: float = 0.05,
) -> dict[str, Any]:
    """Assess global and local Moran sensitivity across k-nearest-neighbor graphs.

    Each specification rebuilds the symmetrized, row-standardized kNN weights.
    Local cluster agreement is descriptive and is not a substitute for spatial
    inference under a pre-specified weights matrix.
    """
    x = np.asarray(values, dtype=float).reshape(-1)
    coords = np.asarray(coordinates, dtype=float)
    if coords.ndim != 2 or coords.shape[0] != x.size:
        raise ValueError("coordinates and values must have matching observations")
    if not np.isfinite(x).all():
        raise ValueError("values must be finite")
    if not isinstance(k_values, list) or len(k_values) < 2:
        raise ValueError("k_values must contain at least two specifications")
    if any(isinstance(k, bool) or not isinstance(k, int) for k in k_values):
        raise ValueError("each k value must be an integer")
    if len(set(k_values)) != len(k_values):
        raise ValueError("k_values must be unique")
    if any(k < 1 or k >= x.size for k in k_values):
        raise ValueError("each k must be between 1 and n-1")
    if not 0 < significance_level < 1:
        raise ValueError("significance_level must be between 0 and 1")
    if labels is not None and len(labels) != x.size:
        raise ValueError("labels length must match values")

    local_results: dict[int, pd.DataFrame] = {}
    summary: list[dict[str, Any]] = []
    for k in k_values:
        global_result = morans_i(
            x, coords, k_neighbors=k, permutations=permutations,
            random_state=random_state,
        )
        local_result = local_morans_i(
            x, coords, labels=labels, k_neighbors=k,
            permutations=permutations, random_state=random_state,
        )
        local_results[k] = local_result
        significant = local_result["p_value_bh"] <= significance_level
        summary.append({
            "k_neighbors": k,
            "morans_i": global_result["morans_i"],
            "global_p_value": global_result["p_value_two_sided"],
            "significant_local_count": int(significant.sum()),
            "significant_local_fraction": float(significant.mean()),
        })

    pairwise: list[dict[str, Any]] = []
    for index, k_left in enumerate(k_values):
        left = local_results[k_left]
        left_sig = left["p_value_bh"].to_numpy() <= significance_level
        left_quad = left["quadrant"].to_numpy()
        for k_right in k_values[index + 1:]:
            right = local_results[k_right]
            right_sig = right["p_value_bh"].to_numpy() <= significance_level
            right_quad = right["quadrant"].to_numpy()
            union = int(np.logical_or(left_sig, right_sig).sum())
            intersection = int(np.logical_and(left_sig, right_sig).sum())
            pairwise.append({
                "k_left": k_left,
                "k_right": k_right,
                "quadrant_agreement": float(np.mean(left_quad == right_quad)),
                "significant_set_jaccard": (
                    1.0 if union == 0 else float(intersection / union)
                ),
            })
    return {
        "summary": pd.DataFrame(summary),
        "pairwise_stability": pd.DataFrame(pairwise),
        "local_results": local_results,
        "significance_level": float(significance_level),
        "permutations": permutations,
        "random_state": random_state,
    }
