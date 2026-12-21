import numpy as np
import pandas as pd
import pytest

from lifehist import plot
from lifehist import schema as s

TREND = pd.Series(dict(prefactor=0.5, exponent=0.8))


def test_fold_from_trend_is_unchanged_by_dividing_by_mass():
    d = pd.DataFrame({s.ADULT_MASS: [1e3, 1e5], s.YOUNG_MASS_RATE: [2 * 0.5 * 1e3 ** 0.8, 100.0]})
    fold = plot.fold_from_trend(d, TREND)
    assert fold.iloc[0] == pytest.approx(2.0)
    per_mass = (d[s.YOUNG_MASS_RATE] / d[s.ADULT_MASS]) / (0.5 * d[s.ADULT_MASS] ** -0.2)
    assert np.allclose(fold, per_mass)


def test_trend_band_brackets_draws_as_fold_of_trend():
    # Draws equal to the trend, and 2x above it: the band runs from 1x to 2x
    # at any mass (ci=100 takes min and max).
    boot = pd.DataFrame(dict(slope=[0.8, 0.8], intercept=np.log([0.5, 1.0])))
    lo, hi = plot.trend_band(boot, TREND, [10.0, 1e6], ci=100)
    assert np.allclose(lo, 1) and np.allclose(hi, 2)


def test_genus_deviation_groups_sorted_and_filtered():
    mammals = pd.DataFrame({'genus': ['A'] * 3 + ['B'] * 3 + ['C'],
                            s.ADULT_MASS: [1e3] * 7,
                            s.YOUNG_MASS_RATE: 0.5 * 1e3 ** 0.8 * np.array([3, 3, 3, .5, .5, .5, 1.])})
    livestock = pd.DataFrame({s.GROUP: ['Pig', 'Pig'], s.ADULT_MASS: [1e5, 1e5],
                              s.YOUNG_MASS_RATE: [2 * 0.5 * 1e5 ** 0.8] * 2})
    groups = plot.genus_deviation_groups(mammals, livestock, TREND, min_species=3)
    assert [g['label'] for g in groups] == ['B', 'pigs', 'A']     # C has 1 species
    assert groups[1]['group'] == 'Pig' and groups[1]['color'] is not None


def test_genus_mass_groups_sorted_by_geometric_mean_mass():
    import pandas as pd
    from lifehist import plot, schema as s
    mammals = pd.DataFrame({'genus': ['A'] * 3 + ['B'] * 3 + ['C'] * 2,
                            s.ADULT_MASS: [10, 1000, 100, 1, 10, 100, 5, 5],
                            s.LITTER_SIZE: [1, 2, 3, 4, 5, 6, 7, 8]})
    livestock = pd.DataFrame({s.GROUP: ['Pig', 'Pig'], s.ADULT_MASS: [1e5, 1e5],
                              s.LITTER_SIZE: [10, 12]})
    groups = plot.genus_mass_groups(mammals, livestock, s.LITTER_SIZE)
    assert [g['label'] for g in groups] == ['B', 'A', 'pigs']  # C has < 3 species
    assert np.isclose(groups[1]['gmean_mass'], 100)


def test_genus_litter_deviation_points_geometric_means():
    from types import SimpleNamespace
    from lifehist import schema as s
    trend = SimpleNamespace(prefactor=1.0, exponent=1.0)  # fold = rate / mass
    mammals = pd.DataFrame({'genus': ['A'] * 3 + ['B'],
                            s.ADULT_MASS: [1, 1, 1, 1],
                            s.YOUNG_MASS_RATE: [1, 4, 16, 2],
                            s.LITTER_SIZE: [1, 2, 4, 3]})
    pts = plot.genus_litter_deviation_points(mammals, trend)
    assert pts.genus.tolist() == ['A']  # B has < 3 species
    assert np.isclose(pts.fold[0], 4) and np.isclose(pts.litter_size[0], 2)


def test_wild_scatter_gsd_ignores_missing_and_uses_trend():
    from types import SimpleNamespace
    trend = SimpleNamespace(prefactor=1.0, exponent=1.0)
    m = pd.DataFrame({s.ADULT_MASS: [10.0, 10.0, 10.0, np.nan],
                      s.YOUNG_MASS_RATE: [5.0, 10.0, 20.0, 1.0]})
    # folds 0.5, 1, 2: log SD (ddof 1) = ln 2, so the geometric SD is 2
    assert plot.wild_scatter_gsd(m, trend) == pytest.approx(2.0)
