"""Stress tests for spatial weights sensitivity using synthetic coordinates."""
import numpy as np
import pytest

from projects.gridflow.app.spatial_analysis import moran_weights_sensitivity


def _coordinates():
    return np.array([[x, y] for y in range(3) for x in range(3)], dtype=float)


def test_spatial_sensitivity_is_reproducible_under_fixed_seed():
    values = np.array([1, 1, 2, 1, 3, 2, 7, 8, 9], dtype=float)
    args = dict(k_values=[2, 3, 4], permutations=99, random_state=19)
    first = moran_weights_sensitivity(values, _coordinates(), **args)
    second = moran_weights_sensitivity(values, _coordinates(), **args)
    assert first["summary"].equals(second["summary"])
    assert first["pairwise_stability"].equals(second["pairwise_stability"])


def test_small_coordinate_perturbation_preserves_valid_sensitivity_outputs():
    values = np.array([1, 1, 2, 1, 3, 2, 7, 8, 9], dtype=float)
    coords = _coordinates()
    perturbed = coords + np.random.default_rng(7).normal(0, 0.01, coords.shape)
    result = moran_weights_sensitivity(
        values, perturbed, k_values=[2, 3, 4], permutations=99, random_state=7
    )
    assert set(result["local_results"]) == {2, 3, 4}
    assert result["summary"]["morans_i"].notna().all()
    assert result["pairwise_stability"]["quadrant_agreement"].between(0, 1).all()


@pytest.mark.parametrize("coordinates", [
    np.zeros((9, 2)),
    np.full((9, 2), np.nan),
    np.zeros((8, 2)),
])
def test_invalid_or_degenerate_coordinates_fail_closed(coordinates):
    with pytest.raises(ValueError):
        moran_weights_sensitivity(
            np.arange(9, dtype=float), coordinates,
            k_values=[2, 3], permutations=99
        )
