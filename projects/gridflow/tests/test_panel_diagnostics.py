import pandas as pd
import pytest

from projects.gridflow.app.panel_diagnostics import panel_structure_report


def test_balanced_panel_is_identified():
    frame = pd.DataFrame({"municipality": ["A", "A", "B", "B"], "month": [1, 2, 1, 2]})
    report = panel_structure_report(frame, entity_col="municipality", time_col="month")
    assert report["is_balanced"] is True
    assert report["mean_entity_coverage"] == 1.0


def test_unbalanced_panel_reports_missing_period_without_imputing_zero():
    frame = pd.DataFrame({"municipality": ["A", "A", "B"], "month": [1, 2, 1]})
    report = panel_structure_report(
        frame, entity_col="municipality", time_col="month", expected_periods=[1, 2, 3]
    )
    assert report["is_balanced"] is False
    assert report["entity_coverage"]["B"]["missing_periods"] == [2, 3]


def test_duplicate_and_null_keys_are_counted():
    frame = pd.DataFrame({"id": ["A", "A", None], "period": [1, 1, 2]})
    report = panel_structure_report(frame, entity_col="id", time_col="period")
    assert report["duplicate_entity_time_keys"] == 1
    assert report["null_key_rows"] == 1


def test_invalid_calendar_is_rejected():
    frame = pd.DataFrame({"id": ["A"], "period": [1]})
    with pytest.raises(ValueError):
        panel_structure_report(frame, entity_col="id", time_col="period", expected_periods=[1, 1])
