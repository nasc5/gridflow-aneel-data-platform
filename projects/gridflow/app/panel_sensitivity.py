"""Leave-one-cluster-out sensitivity for two-way fixed-effects estimates."""
from __future__ import annotations

import pandas as pd

from projects.gridflow.app.panel_econometrics import two_way_fixed_effects


def leave_one_cluster_out(
    frame: pd.DataFrame,
    *,
    entity_col: str,
    time_col: str,
    outcome_col: str,
    regressors: list[str],
    cluster_col: str | None = None,
    minimum_clusters: int = 4,
) -> dict[str, object]:
    """Refit the same specification after removing each cluster in turn.

    Reports coefficient ranges and sign stability. It is a sensitivity
    diagnostic, not a model-selection rule or causal validation procedure.
    """
    cluster_col = cluster_col or entity_col
    if cluster_col not in frame.columns:
        raise ValueError(f"Missing cluster column: {cluster_col}")
    if isinstance(minimum_clusters, bool) or not isinstance(minimum_clusters, int) or minimum_clusters < 3:
        raise ValueError("minimum_clusters must be an integer >= 3")
    clusters = list(pd.unique(frame[cluster_col].dropna()))
    if len(clusters) < minimum_clusters:
        raise ValueError("Insufficient clusters for leave-one-cluster-out analysis")
    full = two_way_fixed_effects(
        frame, entity_col=entity_col, time_col=time_col, outcome_col=outcome_col,
        regressors=regressors, cluster_col=cluster_col,
    )
    estimates = {name: [] for name in regressors}
    failures = []
    for cluster in clusters:
        reduced = frame.loc[frame[cluster_col] != cluster].copy()
        try:
            fit = two_way_fixed_effects(
                reduced, entity_col=entity_col, time_col=time_col,
                outcome_col=outcome_col, regressors=regressors, cluster_col=cluster_col,
            )
            for name in regressors:
                estimates[name].append({
                    "omitted_cluster": str(cluster),
                    "coefficient": fit["coefficients"][name]["coefficient"],
                })
        except (ValueError, KeyError, ArithmeticError) as exc:
            failures.append({"omitted_cluster": str(cluster), "reason": str(exc)})
    summary = {}
    for name, rows in estimates.items():
        values = [row["coefficient"] for row in rows]
        baseline = full["coefficients"][name]["coefficient"]
        signs = {1 if value > 0 else -1 if value < 0 else 0 for value in values}
        summary[name] = {
            "baseline_coefficient": baseline,
            "successful_refits": len(values),
            "failed_refits": len(failures),
            "leave_one_out_min": min(values) if values else None,
            "leave_one_out_max": max(values) if values else None,
            "sign_stable": bool(values) and all(
                (value > 0) == (baseline > 0) if baseline != 0 else value == 0
                for value in values
            ),
            "estimates": rows,
        }
    return {
        "n_clusters": len(clusters),
        "cluster_column": cluster_col,
        "coefficients": summary,
        "failed_refits": failures,
        "warning": "Leave-one-cluster-out stability does not eliminate omitted-variable bias, reverse causality, spatial dependence or weak identification.",
    }
