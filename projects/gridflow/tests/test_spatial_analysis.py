import numpy as np
import pandas as pd
import pytest

from projects.gridflow.app.spatial_analysis import (
    concentration_index,
    local_morans_i,
    morans_i,
)


def sample_coordinates():
    return np.array([
        [0, 0], [0, 1], [0, 2],
        [1, 0], [1, 1], [1, 2],
        [2, 0], [2, 1], [2, 2],
    ], dtype=float)


def test_global_moran_is_reproducible():
    values = [1, 1, 1, 1, 2, 2, 8, 8, 8]
    first = morans_i(values, sample_coordinates(), k_neighbors=3, permutations=199)
    second = morans_i(values, sample_coordinates(), k_neighbors=3, permutations=199)
    assert first == second
    assert -1 <= first["morans_i"] <= 1
    assert 0 < first["p_value_two_sided"] <= 1


def test_local_moran_returns_quadrants_and_adjusted_p_values():
    result = local_morans_i(
        [1, 1, 1, 1, 2, 2, 8, 8, 8],
        sample_coordinates(),
        labels=[f"m{i}" for i in range(9)],
        k_neighbors=3,
        permutations=99,
    )
    assert len(result) == 9
    assert set(result["quadrant"]).issubset({"high-high", "low-low", "high-low", "low-high"})
    assert ((result["p_value_bh"] >= 0) & (result["p_value_bh"] <= 1)).all()


def test_moran_rejects_constant_values():
    with pytest.raises(ValueError, match="constant"):
        morans_i(np.ones(9), sample_coordinates(), permutations=99)


def test_hhi_and_normalized_hhi():
    frame = pd.DataFrame({"state": ["PB", "PB", "PE"], "capacity": [30, 20, 50]})
    result = concentration_index(frame, group_col="state", value_col="capacity")
    assert result["hhi"] == pytest.approx(0.5)
    assert result["normalized_hhi"] == pytest.approx(0.0)


def test_hhi_rejects_infinite_values():
    frame = pd.DataFrame({"state": ["PB", "PE"], "capacity": [10.0, np.inf]})
    with pytest.raises(ValueError, match="finite"):
        concentration_index(frame, group_col="state", value_col="capacity")


def test_hhi_rejects_negative_values():
    frame = pd.DataFrame({"state": ["PB"], "capacity": [-1]})
    with pytest.raises(ValueError, match="non-negative"):
        concentration_index(frame, group_col="state", value_col="capacity")

def test_local_moran_permutation_results_are_reproducible():
    values = [1, 1, 1, 1, 2, 2, 8, 8, 8]
    first = local_morans_i(values, sample_coordinates(), k_neighbors=3, permutations=99)
    second = local_morans_i(values, sample_coordinates(), k_neighbors=3, permutations=99)
    pd.testing.assert_frame_equal(first, second)


def test_moran_rejects_boolean_permutation_count():
    with pytest.raises(ValueError, match="permutations"):
        morans_i([1, 2, 3, 4, 5, 6, 7, 8, 9], sample_coordinates(), permutations=True)


def test_moran_weights_sensitivity_reports_global_and_local_stability():
    from projects.gridflow.app.spatial_analysis import moran_weights_sensitivity

    result = moran_weights_sensitivity(
        [1, 1, 1, 1, 2, 2, 8, 8, 8],
        sample_coordinates(),
        k_values=[2, 3, 4],
        permutations=99,
        labels=[f"m{i}" for i in range(9)],
    )
    assert result["summary"]["k_neighbors"].tolist() == [2, 3, 4]
    assert len(result["pairwise_stability"]) == 3
    assert result["summary"]["morans_i"].between(-1, 1).all()
    assert result["pairwise_stability"]["quadrant_agreement"].between(0, 1).all()
    assert result["pairwise_stability"]["significant_set_jaccard"].between(0, 1).all()
    assert set(result["local_results"]) == {2, 3, 4}


@pytest.mark.parametrize("k_values", [[2], [2, 2], [0, 3], [2, True]])
def test_moran_weights_sensitivity_rejects_invalid_k_values(k_values):
    from projects.gridflow.app.spatial_analysis import moran_weights_sensitivity

    with pytest.raises(ValueError):
        moran_weights_sensitivity(
            np.arange(9, dtype=float),
            sample_coordinates(),
            k_values=k_values,
            permutations=99,
        )


def test_moran_weights_sensitivity_rejects_invalid_significance_level():
    from projects.gridflow.app.spatial_analysis import moran_weights_sensitivity

    with pytest.raises(ValueError, match="significance_level"):
        moran_weights_sensitivity(
            np.arange(9, dtype=float),
            sample_coordinates(),
            k_values=[2, 3],
            permutations=99,
            significance_level=1.0,
        )
