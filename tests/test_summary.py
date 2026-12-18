"""The combined table of all fits."""
import numpy as np
import pandas as pd
import pytest

from lifehist import summary


def odr():
    return pd.DataFrame([dict(trait='young_mass_rate_g_per_yr', subset=sub, exponent=0.78,
                              prefactor=0.8, r=0.95, n=100, rmse_fold=2.0, exponent_se=0.01,
                              exponent_lo=0.76, exponent_hi=0.80, prefactor_lo=0.7,
                              prefactor_hi=0.9, n_boot=1000)
                         for sub in ['wild', 'livestock', 'combined']])


def phylo():
    return pd.DataFrame([dict(
        trait='young_mass_rate_g_per_yr', subset='wild + livestock', tree='upham2019',
        n=50, r=0.94, ols_slope=0.70, ols_se=0.01, ols_intercept=0.0, ols_intercept_se=0.1,
        pgls_slope=0.63, pgls_se=0.02, pgls_intercept=np.log(2), pgls_intercept_se=0.2,
        pgls_lambda=0.85, rma_slope=0.745, rma_intercept=np.log(0.5), prma_slope=0.85,
        prma_intercept=np.log(0.3), prma_lambda=0.9, prma_r=0.72)])


def test_one_row_per_method_with_shared_columns():
    out = summary.all_fits(odr(), phylo())
    assert list(out.columns) == summary.COLUMNS
    assert len(out) == 3 + 4
    assert out.method.tolist() == ['ODR'] * 3 + ['OLS', 'PGLS', 'RMA', 'phylo. RMA']
    assert out.subset.tolist()[:3] == ['wild', 'livestock', 'combined']


def test_phylo_rows_values():
    rows = summary.phylo_rows(phylo()).set_index('method')
    pgls = rows.loc['PGLS']
    assert pgls.exponent == 0.63
    assert pgls.exponent_lo == pytest.approx(0.63 - 1.96 * 0.02)
    assert pgls.prefactor == pytest.approx(2.0)
    assert pgls.prefactor_hi == pytest.approx(2 * np.exp(1.96 * 0.2))
    assert pgls.pagel_lambda == 0.85 and np.isnan(pgls.phylo_r)
    rma = rows.loc['RMA']
    assert rma.prefactor == pytest.approx(0.5) and np.isnan(rma.exponent_lo)
    prma = rows.loc['phylo. RMA']
    assert prma.phylo_r == 0.72 and prma.pagel_lambda == 0.9
    assert (rows.livestock_as == 'species means').all() and (rows.tree == 'upham2019').all()


def test_odr_rows_label_livestock_as_breeds():
    rows = summary.odr_rows(odr()).set_index('subset')
    assert rows.loc['combined', 'livestock_as'] == 'breeds'
    assert rows.loc['wild', 'livestock_as'] == ''
    assert (rows.tree == 'none').all() and (rows.method == 'ODR').all()
    assert rows.loc['wild', 'interval'].startswith('bootstrap 1000')
