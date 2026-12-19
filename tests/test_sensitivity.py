"""Livestock adult-mass option and the female vs. sex-mean comparison."""
import numpy as np
import pandas as pd
import pytest

from lifehist import schema as s
from lifehist.preprocess import livestock_adult_mass
from lifehist.sensitivity import species_ratios


def test_female_mode_prefers_female_then_male():
    mass, src = livestock_adult_mass([600, 500, np.nan, np.nan], [400, np.nan, 300, np.nan])
    assert list(mass[:3]) == [400, 500, 300] and np.isnan(mass[3])
    assert list(src) == ['female', 'male', 'female', None]


def test_sex_mean_mode_averages_when_both_reported():
    mass, src = livestock_adult_mass([600, 500, np.nan], [400, np.nan, 300], 'sex_mean')
    assert list(mass) == [500, 500, 300]
    assert list(src) == ['sex_mean', 'male', 'female']


def test_unknown_mode_rejected():
    with pytest.raises(ValueError, match='fao.adult_mass'):
        livestock_adult_mass([1], [1], 'male')


def test_ratio_is_median_rate_over_trend_at_median_mass():
    lv = pd.DataFrame({s.GROUP: ['Cattle'] * 3,
                       s.ADULT_MASS: [100.0, 400.0, 900.0],
                       s.YOUNG_MASS_RATE: [10.0, 40.0, 50.0]})
    r = species_ratios(lv, [('T', 2.0, 0.5)]).iloc[0]
    assert r.n == 3 and r.adult_mass_g == 400
    assert r['ratio_T'] == pytest.approx(40 / (2.0 * 400 ** 0.5))
