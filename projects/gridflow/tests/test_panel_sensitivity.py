import numpy as np
import pandas as pd
import pytest

from projects.gridflow.app.panel_sensitivity import leave_one_cluster_out


def _panel():
    rows = []
    for entity in range(6):
        for period in range(4):
            x = float((period + 1) * (entity + 1))
            rows.append({
                "entity": entity, "period": period, "x": x,
                "y": 2.0 * x + entity * 0.4 + period * 0.2 + np.sin(entity + period) * 0.03,
            })
    return pd.DataFrame(rows)


def test_leave_one_cluster_out_reports_all_refits():
    result = leave_one_cluster_out(
        _panel(), entity_col="entity", time_col="period",
        outcome_col="y", regressors=["x"], minimum_clusters=4,
    )
    assert result["n_clusters"] == 6
    assert result["coefficients"]["x"]["successful_refits"] == 6
    assert result["coefficients"]["x"]["leave_one_out_min"] is not None


def test_insufficient_clusters_is_rejected():
    with pytest.raises(ValueError, match="Insufficient clusters"):
        leave_one_cluster_out(
            _panel().query("entity < 2"), entity_col="entity", time_col="period",
            outcome_col="y", regressors=["x"], minimum_clusters=4,
        )
