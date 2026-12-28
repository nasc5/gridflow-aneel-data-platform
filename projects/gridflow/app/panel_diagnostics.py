"""Structural diagnostics for entity-time panels."""
from __future__ import annotations

import pandas as pd


def panel_structure_report(
    frame: pd.DataFrame,
    *,
    entity_col: str,
    time_col: str,
    expected_periods=None,
) -> dict[str, object]:
    """Describe panel balance, duplicate keys and entity coverage.

    This function does not impute missing observations or infer why an entity
    is absent. expected_periods, when supplied, defines the reporting calendar.
    """
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("frame must be a pandas DataFrame")
    if entity_col == time_col:
        raise ValueError("entity_col and time_col must be different")
    missing_columns = [name for name in (entity_col, time_col) if name not in frame.columns]
    if missing_columns:
        raise ValueError(f"Missing panel key columns: {missing_columns}")
    data = frame[[entity_col, time_col]].copy()
    null_key_rows = int(data.isna().any(axis=1).sum())
    valid = data.dropna()
    duplicate_mask = valid.duplicated([entity_col, time_col], keep=False)
    duplicate_rows = int(duplicate_mask.sum())
    duplicate_keys = int(valid.loc[duplicate_mask, [entity_col, time_col]].drop_duplicates().shape[0])

    periods = list(expected_periods) if expected_periods is not None else sorted(valid[time_col].unique().tolist())
    if len(set(periods)) != len(periods):
        raise ValueError("expected_periods must not contain duplicates")
    if not periods:
        raise ValueError("At least one reporting period is required")
    period_set = set(periods)
    outside_calendar = int((~valid[time_col].isin(period_set)).sum())
    in_calendar = valid[valid[time_col].isin(period_set)]
    entities = sorted(in_calendar[entity_col].unique().tolist(), key=str)
    coverage = {}
    for entity in entities:
        observed = set(in_calendar.loc[in_calendar[entity_col] == entity, time_col].tolist())
        coverage[str(entity)] = {
            "observed_periods": len(observed),
            "missing_periods": [period for period in periods if period not in observed],
            "coverage_rate": len(observed) / len(periods),
        }
    rates = [item["coverage_rate"] for item in coverage.values()]
    return {
        "n_rows": int(len(frame)),
        "n_valid_key_rows": int(len(valid)),
        "n_entities": len(entities),
        "n_periods": len(periods),
        "null_key_rows": null_key_rows,
        "duplicate_key_rows": duplicate_rows,
        "duplicate_entity_time_keys": duplicate_keys,
        "rows_outside_reporting_calendar": outside_calendar,
        "is_balanced": bool(
            null_key_rows == 0 and duplicate_rows == 0 and outside_calendar == 0
            and rates and all(rate == 1.0 for rate in rates)
        ),
        "mean_entity_coverage": sum(rates) / len(rates) if rates else 0.0,
        "entity_coverage": coverage,
        "warning": "Coverage gaps are descriptive; they do not distinguish non-operation, reporting failure or true zero.",
    }
