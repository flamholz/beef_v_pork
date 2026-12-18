"""One long-format table of every power-law fit (tables/all_fits.csv).

Rows: trait x data subset x tree x method. Columns are the same for every
method; values a method doesn't produce are left empty.

  method     tree        subsets                       livestock as   interval
  ODR        none        wild, livestock, combined     breeds         bootstrap percentile
  OLS        taxonomy,   wild, wild + livestock        species means  +/- 1.96 SE
  PGLS       upham2019   (one tip per livestock                       +/- 1.96 SE
  RMA                     species)                                    none
  phylo. RMA                                                          none

OLS and RMA ignore relatedness but are run on the same tips as PGLS and
phylo. RMA (for upham2019, species not in the tree are dropped), so each pair
is directly comparable. The prefactor is the fitted value at adult mass 1 g.
"""

import numpy as np
import pandas as pd

from .fit import FIT_TRAITS

COLUMNS = ['trait', 'subset', 'livestock_as', 'tree', 'method', 'n', 'exponent',
           'exponent_se', 'exponent_lo', 'exponent_hi', 'interval', 'prefactor',
           'prefactor_lo', 'prefactor_hi', 'r', 'phylo_r', 'pagel_lambda', 'rmse_fold']

Z95 = 1.96


def odr_rows(fits):
    """Rows for the ODR fits (results/fits.csv), with bootstrap intervals."""
    out = fits.copy()
    out['tree'] = 'none'
    out['method'] = 'ODR'
    out['livestock_as'] = np.where(out.subset == 'wild', '', 'breeds')
    out['interval'] = [f'bootstrap {int(n)} resamples, 95% percentile' for n in out.n_boot]
    return out.reindex(columns=COLUMNS)


def phylo_rows(fits):
    """Rows for the four methods in each row of phylo_fit.R output."""
    rows = []
    for _, f in fits.iterrows():
        base = dict(trait=f.trait, subset=f.subset, tree=f.tree, n=f.n, r=f.r,
                    livestock_as='species means' if 'livestock' in f.subset else '')
        for method, key, se_key, lam, phylo_r in [
                ('OLS', 'ols', 'ols_se', np.nan, np.nan),
                ('PGLS', 'pgls', 'pgls_se', f.pgls_lambda, np.nan),
                ('RMA', 'rma', None, np.nan, np.nan),
                ('phylo. RMA', 'prma', None, f.prma_lambda, f.prma_r)]:
            row = dict(base, method=method, exponent=f[f'{key}_slope'],
                       prefactor=np.exp(f[f'{key}_intercept']),
                       pagel_lambda=lam, phylo_r=phylo_r)
            if se_key:
                se, ise = f[se_key], f[f'{key}_intercept_se']
                row.update(exponent_se=se, exponent_lo=row['exponent'] - Z95 * se,
                           exponent_hi=row['exponent'] + Z95 * se,
                           prefactor_lo=np.exp(f[f'{key}_intercept'] - Z95 * ise),
                           prefactor_hi=np.exp(f[f'{key}_intercept'] + Z95 * ise),
                           interval='+/- 1.96 SE')
            rows.append(row)
    return pd.DataFrame(rows).reindex(columns=COLUMNS)


METHOD_ORDER = ['ODR', 'OLS', 'PGLS', 'RMA', 'phylo. RMA']
TREE_ORDER = ['none', 'taxonomy', 'upham2019']
SUBSET_ORDER = ['wild', 'livestock', 'combined', 'wild + livestock']


def all_fits(odr_fits, phylo_fits):
    out = pd.concat([odr_rows(odr_fits), phylo_rows(phylo_fits)], ignore_index=True)
    order = {'trait': FIT_TRAITS, 'subset': SUBSET_ORDER, 'tree': TREE_ORDER,
             'method': METHOD_ORDER}
    return out.sort_values(list(order), key=lambda c: c.map(
        {v: i for i, v in enumerate(order[c.name])}), kind='stable').reset_index(drop=True)
