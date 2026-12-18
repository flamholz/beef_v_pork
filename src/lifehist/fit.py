"""Power-law fits by orthogonal distance regression (ODR) on log-transformed data.

Same method as notebooks/power_laws.py:fit_power_law_odr. ODR minimizes the
distance in both x and y, since neither variable is measured without error.
"""

import numpy as np
import pandas as pd
from scipy import odr
from scipy.stats import linregress, pearsonr

from . import schema as s

FIT_TRAITS = [s.NEONATE_MASS, s.LITTER_SIZE, s.LITTERS_PER_YEAR,
              s.YOUNG_PER_YEAR, s.YOUNG_MASS_RATE]


def fit_power_law(x, y):
    """Fit y = prefactor * x**exponent. Uses only pairs where both are positive.

    Returns a dict: exponent, prefactor, r (Pearson, log-log), n, rmse_fold
    (exp of the RMS log residual, i.e. the typical fold error of the fit).
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    ok = np.isfinite(x) & np.isfinite(y) & (x > 0) & (y > 0)
    lx, ly = np.log(x[ok]), np.log(y[ok])
    if lx.size < 3:
        raise ValueError(f'need at least 3 points to fit, got {lx.size}')

    ols = linregress(lx, ly)
    model = odr.Model(lambda p, t: p[0] * t + p[1])
    out = odr.ODR(odr.Data(lx, ly), model, beta0=[ols.slope, ols.intercept]).run()
    slope, intercept = out.beta
    resid = ly - (slope * lx + intercept)
    return dict(exponent=slope, prefactor=np.exp(intercept),
                r=pearsonr(lx, ly)[0], n=int(lx.size),
                rmse_fold=float(np.exp(np.sqrt(np.mean(resid ** 2)))))


def fit_all(mammals, livestock, traits=FIT_TRAITS):
    """Fit each trait vs. adult mass for wild mammals, livestock and both combined."""
    subsets = {'wild': mammals, 'livestock': livestock,
               'combined': pd.concat([mammals, livestock], ignore_index=True)}
    rows = []
    for trait in traits:
        for name, d in subsets.items():
            rows.append(dict(trait=trait, subset=name,
                             **fit_power_law(d[s.ADULT_MASS], d[trait])))
    return pd.DataFrame(rows)
