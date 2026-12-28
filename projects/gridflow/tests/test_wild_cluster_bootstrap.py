import numpy as np
import pytest

from projects.gridflow.app.wild_cluster_bootstrap import wild_cluster_bootstrap_test


def _panel():
    rng = np.random.default_rng(91)
    rows = []
    for cluster in range(12):
        effect = rng.normal(0, 1)
        for period in range(5):
            x = rng.normal()
            y = 0.6 * x + effect + 0.15 * period + rng.normal(0, 0.3)
            rows.append((1.0, x, y, cluster))
    values = np.asarray(rows, dtype=float)
    return values[:, 2], values[:, :2], values[:, 3]


def test_restricted_wild_cluster_bootstrap_is_reproducible():
    y, x, clusters = _panel()
    first = wild_cluster_bootstrap_test(
        y, x, clusters, coefficient_index=1, resamples=999, seed=7
    )
    second = wild_cluster_bootstrap_test(
        y, x, clusters, coefficient_index=1, resamples=999, seed=7
    )
    assert first == second
    assert first["n_clusters"] == 12
    assert first["valid_resamples"] >= 900
    assert 0 < first["p_value_two_sided"] <= 1


def test_wild_cluster_bootstrap_rejects_too_few_clusters():
    y, x, clusters = _panel()
    with pytest.raises(ValueError, match="independent clusters"):
        wild_cluster_bootstrap_test(
            y[:15], x[:15], clusters[:15], coefficient_index=1,
            resamples=999, minimum_clusters=6,
        )


def test_wild_cluster_bootstrap_rejects_rank_deficiency():
    y, x, clusters = _panel()
    bad = np.column_stack([x, x[:, 1] * 2])
    with pytest.raises(ValueError, match="full column rank"):
        wild_cluster_bootstrap_test(
            y, bad, clusters, coefficient_index=1, resamples=999
        )


def test_wild_cluster_bootstrap_validates_index_and_draw_count():
    y, x, clusters = _panel()
    with pytest.raises(ValueError, match="coefficient_index"):
        wild_cluster_bootstrap_test(
            y, x, clusters, coefficient_index=4, resamples=999
        )
    with pytest.raises(ValueError, match="at least 999"):
        wild_cluster_bootstrap_test(
            y, x, clusters, coefficient_index=1, resamples=100
        )
