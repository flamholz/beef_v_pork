"""Filters that remove implausible data and record what they removed.

Each filter takes a DataFrame and a FilterLog, and returns a new DataFrame.
Value-level filters set cells to NaN; row-level filters drop rows. Either way,
one log entry is written per removed value (or per dropped row).
"""

import numpy as np
import pandas as pd

from . import schema as s

ROW = '<row>'  # the "column" recorded in the log when a whole row is dropped


class FilterLog:
    """Collects one record per removed value or dropped row."""

    COLUMNS = ['dataset', s.ID, 'column', 'value', 'rule']

    def __init__(self, dataset):
        self.dataset = dataset
        self._records = []

    def add(self, ids, column, values, rule):
        for i, v in zip(ids, values):
            self._records.append((self.dataset, i, column, v, rule))

    def to_frame(self):
        return pd.DataFrame(self._records, columns=self.COLUMNS)

    def __len__(self):
        return len(self._records)


def _ids(df, mask):
    return df.loc[mask, s.ID].tolist()


def set_nan(df, mask, columns, rule, log):
    """Set df.loc[mask, columns] to NaN, logging each non-NaN value removed."""
    df = df.copy()
    mask = pd.Series(mask, index=df.index).fillna(False).astype(bool)
    for col in columns:
        m = mask & df[col].notna()
        log.add(_ids(df, m), col, df.loc[m, col].tolist(), rule)
        df.loc[m, col] = np.nan
    return df


def drop_rows(df, mask, rule, log):
    """Drop rows where mask is True, logging each."""
    mask = pd.Series(mask, index=df.index).fillna(False).astype(bool)
    log.add(_ids(df, mask), ROW, [np.nan] * int(mask.sum()), rule)
    return df[~mask].copy()


def nonpositive_to_nan(df, columns, log):
    """Zero or negative masses, counts and intervals are missing data."""
    for col in columns:
        df = set_nan(df, df[col] <= 0, [col], 'nonpositive', log)
    return df


def neonate_vs_adult(df, neonate_col, adult_col, max_ratio, log, rule=None, where=None,
                     neonate_only=False):
    """Remove both values where the neonate is >= max_ratio of the adult mass
    (optionally only in rows where `where`; only the neonate value with
    neonate_only)."""
    rule = rule or f'neonate >= {max_ratio} x adult'
    mask = df[neonate_col] >= max_ratio * df[adult_col]
    if where is not None:
        mask &= where
    cols = [neonate_col] if neonate_only else [neonate_col, adult_col]
    return set_nan(df, mask, cols, rule, log)


def max_value(df, col, max_val, log, where=None, rule=None):
    """Remove values of col above max_val (optionally only in rows where `where`)."""
    mask = df[col] > max_val
    if where is not None:
        mask &= where
    rule = rule or f'{col} > {max_val}'
    return set_nan(df, mask, [col], rule, log)


def at_or_below(df, col, min_val, log, where=None, rule=None):
    """Remove values of col that are <= min_val (optionally only in rows where `where`)."""
    mask = df[col] <= min_val
    if where is not None:
        mask &= where
    rule = rule or f'{col} <= {min_val}'
    return set_nan(df, mask, [col], rule, log)
