"""Derived fecundity traits, checked against hand calculations."""
import numpy as np
import pandas as pd
import pytest

from lifehist import derive
from lifehist import schema as s


def table(**cols):
    n = len(next(iter(cols.values())))
    base = {c: [np.nan] * n for c in s.MEASURED}
    base.update(cols)
    return pd.DataFrame(base)


def test_litters_per_year_from_interval():
    assert derive.litters_per_year_from_interval([365, 73, 730]).tolist() == [1, 5, 0.5]


@pytest.mark.parametrize('interval', [0, -10, np.nan])
def test_bad_interval_gives_nan_not_inf(interval):
    assert np.isnan(derive.litters_per_year_from_interval([interval])[0])


def test_wild_boar_reported_only():
    # 7 young/litter x 1.5 litters/yr = 10.5 young/yr (old code gave 7/1.5 = 4.67)
    d = derive.add_derived(table(litter_size=[7.0], litters_per_year_reported=[1.5],
                                 neonate_mass_g=[1000.0]))
    assert d[s.YOUNG_PER_YEAR][0] == pytest.approx(10.5)
    assert d[s.YOUNG_MASS_RATE][0] == pytest.approx(10500)


def test_wild_boar_interval_only():
    # 7 x 365/230 = 11.11 young/yr (old code gave 7 x 230/365 = 4.41)
    d = derive.add_derived(table(litter_size=[7.0], interbirth_interval_d=[230.0]))
    assert d[s.YOUNG_PER_YEAR][0] == pytest.approx(7 * 365 / 230)


def test_reported_litters_preferred_over_interval():
    # reported 4/yr wins over the interval's 365/365 = 1/yr
    d = derive.add_derived(table(litter_size=[3.0], litters_per_year_reported=[4.0],
                                 interbirth_interval_d=[365.0], neonate_mass_g=[10.0]))
    assert d[s.LITTERS_PER_YEAR][0] == 4.0
    assert d[s.YOUNG_PER_YEAR][0] == 12.0
    assert d[s.YOUNG_MASS_RATE][0] == 120.0
    assert d.litters_per_year_source[0] == 'reported'


def test_interval_used_when_reported_missing_or_invalid():
    d = derive.add_derived(table(litter_size=[1.0, 1.0],
                                 litters_per_year_reported=[np.nan, 0.0],
                                 interbirth_interval_d=[73.0, 73.0]))
    assert d[s.LITTERS_PER_YEAR].tolist() == [5.0, 5.0]
    assert d.litters_per_year_source.tolist() == ['interval', 'interval']


def test_missing_inputs_propagate_nan():
    d = derive.add_derived(table(litter_size=[np.nan, 2.0, 2.0],
                                 litters_per_year_reported=[1.0, np.nan, 1.0],
                                 neonate_mass_g=[5.0, 5.0, np.nan]))
    assert np.isnan(d[s.YOUNG_PER_YEAR][0])   # no litter size
    assert np.isnan(d[s.YOUNG_PER_YEAR][1])   # no litters/yr at all
    assert d.litters_per_year_source[1] is None
    assert d[s.YOUNG_PER_YEAR][2] == 2.0
    assert np.isnan(d[s.YOUNG_MASS_RATE][2])  # no neonate mass


def test_days_per_year_is_used():
    d = derive.add_derived(table(litter_size=[1.0], interbirth_interval_d=[100.0]),
                           days_per_year=200.0)
    assert d[s.LITTERS_PER_YEAR][0] == pytest.approx(2.0)


def test_input_not_modified():
    t = table(litter_size=[1.0], litters_per_year_reported=[1.0])
    derive.add_derived(t)
    assert s.YOUNG_PER_YEAR not in t
