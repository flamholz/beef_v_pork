"""Filter primitives: what is removed, and that the log matches."""
import numpy as np
import pandas as pd

from lifehist import filters as f
from lifehist import schema as s


def frame(**cols):
    n = len(next(iter(cols.values())))
    return pd.DataFrame({s.ID: [f'r{i}' for i in range(n)], **cols})


def test_set_nan_logs_only_values_actually_removed():
    df = frame(x=[1.0, np.nan, 3.0])
    log = f.FilterLog('t')
    out = f.set_nan(df, [True, True, False], ['x'], 'rule', log)
    assert out.x.isna().tolist() == [True, True, False]
    logged = log.to_frame()
    assert logged[s.ID].tolist() == ['r0']   # r1 was already NaN
    assert logged.value.tolist() == [1.0]
    assert df.x[0] == 1.0                    # input untouched


def test_drop_rows_logs_each_row():
    df = frame(x=[1, 2, 3])
    log = f.FilterLog('t')
    out = f.drop_rows(df, df.x >= 2, 'big', log)
    assert out[s.ID].tolist() == ['r0']
    assert log.to_frame()[s.ID].tolist() == ['r1', 'r2']
    assert (log.to_frame().column == f.ROW).all()


def test_nonpositive_to_nan():
    df = frame(x=[0.0, -1.0, 2.0, np.nan])
    log = f.FilterLog('t')
    out = f.nonpositive_to_nan(df, ['x'], log)
    assert out.x.tolist()[2] == 2.0
    assert out.x.isna().sum() == 3
    assert len(log) == 2


def test_neonate_vs_adult_removes_both_values_at_threshold():
    df = frame(neo=[9.0, 8.9, 20.0, 5.0], adult=[10.0, 10.0, 10.0, np.nan])
    log = f.FilterLog('t')
    out = f.neonate_vs_adult(df, 'neo', 'adult', 0.9, log)
    # ratio 0.9 (exactly at threshold) and 2.0 removed; 0.89 kept; NaN adult kept
    assert out.neo.isna().tolist() == [True, False, True, False]
    assert out.adult.isna().tolist() == [True, False, True, True]
    assert len(log) == 4


def test_max_value_boundary_and_where():
    df = frame(ls=[10.0, 10.5, 12.0], sp=['Goat', 'Goat', 'Pig'])
    log = f.FilterLog('t')
    out = f.max_value(df, 'ls', 10, log, where=df.sp == 'Goat')
    assert out.ls.tolist()[0] == 10.0        # == max is kept
    assert np.isnan(out.ls[1])
    assert out.ls[2] == 12.0                 # pigs exempt


def test_at_or_below_boundary():
    df = frame(i=[20.0, 20.1, 5.0])
    log = f.FilterLog('t')
    out = f.at_or_below(df, 'i', 20, log)
    assert out.i.isna().tolist() == [True, False, True]


def test_neonate_vs_adult_where_and_neonate_only():
    df = frame(n=[0.2, 0.2, 0.01], a=[2.0, 2.0, 2.0], sp=['R', 'X', 'R'])
    log = f.FilterLog('t')
    out = f.neonate_vs_adult(df, 'n', 'a', 0.065, log, where=df.sp == 'R', neonate_only=True)
    assert out.n.isna().tolist() == [True, False, False]
    assert out.a.notna().all()
