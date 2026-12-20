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
