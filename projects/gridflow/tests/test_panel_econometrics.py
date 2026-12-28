import numpy as np
import pandas as pd
import pytest

from projects.gridflow.app.panel_econometrics import two_way_fixed_effects


def make_panel():
    rows = []
    entity_effects = {"A": 1.0, "B": 2.0, "C": -1.0, "D": 0.5}
    for t in range(8):
        for entity, effect in entity_effects.items():
            x = float((t + 1) * (ord(entity) - 64))
            rows.append({"municipality": entity, "month": t, "x": x, "y": 3.0 * x + effect + 0.7 * t})
    return pd.DataFrame(rows)


def test_two_way_fixed_effects_recovers_slope_in_balanced_fixture():
    result = two_way_fixed_effects(
        make_panel(), entity_col="municipality", time_col="month",
        outcome_col="y", regressors=["x"],
    )
    assert result["n_observations"] == 32
    assert result["n_clusters"] == 4
    assert result["coefficients"]["x"]["coefficient"] == pytest.approx(3.0)
    assert "not causal" in result["warning"].lower()


def test_panel_model_rejects_missing_required_columns():
    with pytest.raises(ValueError, match="Missing"):
        two_way_fixed_effects(pd.DataFrame({"a": [1]}), entity_col="a", time_col="t", outcome_col="y", regressors=["x"])


def test_panel_model_rejects_rank_deficiency():
    frame = make_panel()
    frame["x2"] = frame["x"] * 2
    with pytest.raises(ValueError, match="rank deficient"):
        two_way_fixed_effects(frame, entity_col="municipality", time_col="month", outcome_col="y", regressors=["x", "x2"])
