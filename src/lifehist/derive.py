"""Derived fecundity traits.

    litters/yr       = reported litters/yr, or days_per_year / interbirth interval if not reported
    young/yr         = litter size x litters/yr
    young mass rate  = neonate mass x young/yr        (g/yr)

The reported value is preferred because days_per_year / interval assumes
breeding all year. For seasonal breeders the interval only holds during the
breeding season: among wild mammals reporting both, the interval-based
estimate is a median ~3x too high where it exceeds 6 litters/yr.
"""

import numpy as np
import pandas as pd

from . import schema as s


def litters_per_year_from_interval(interval_d, days_per_year=365.0):
    interval_d = pd.Series(interval_d, dtype=float)
    return days_per_year / interval_d.where(interval_d > 0)


def litters_per_year(reported, interval_d, days_per_year=365.0):
    reported = pd.Series(reported, dtype=float)
    from_interval = litters_per_year_from_interval(interval_d, days_per_year)
    from_interval.index = reported.index
    return reported.where(reported > 0).fillna(from_interval)


def litters_per_year_source(reported, interval_d):
    has_r = pd.Series(reported).gt(0).to_numpy()
    has_i = pd.Series(interval_d).gt(0).to_numpy()
    return np.select([has_r, has_i], ['reported', 'interval'], None)


def add_derived(df, days_per_year=365.0):
    df = df.copy()
    df[s.LITTERS_PER_YEAR] = litters_per_year(
        df[s.LITTERS_PER_YEAR_REPORTED], df[s.INTERBIRTH_INTERVAL], days_per_year).values
    df['litters_per_year_source'] = litters_per_year_source(
        df[s.LITTERS_PER_YEAR_REPORTED], df[s.INTERBIRTH_INTERVAL])
    df[s.YOUNG_PER_YEAR] = df[s.LITTER_SIZE] * df[s.LITTERS_PER_YEAR]
    df[s.YOUNG_MASS_RATE] = df[s.NEONATE_MASS] * df[s.YOUNG_PER_YEAR]
    return df
