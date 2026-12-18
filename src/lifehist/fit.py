"""Power-law fits by orthogonal distance regression (ODR) on log-transformed data.

Same method as notebooks/power_laws.py:fit_power_law_odr. ODR minimizes the
distance in both x and y, since neither variable is measured without error.
Uncertainties come from a nonparametric bootstrap: species (or breeds) are
resampled with replacement and the fit repeated.
"""

import numpy as np
import pandas as pd
from scipy import odr
from scipy.stats import linregress, pearsonr

from . import schema as s

FIT_TRAITS = [s.NEONATE_MASS, s.LITTER_SIZE, s.LITTERS_PER_YEAR,
              s.YOUNG_PER_YEAR, s.YOUNG_MASS_RATE]

_MODEL = odr.Model(lambda p, t: p[0] * t + p[1])


def _log_pairs(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    ok = np.isfinite(x) & np.isfinite(y) & (x > 0) & (y > 0)
    lx, ly = np.log(x[ok]), np.log(y[ok])
    if lx.size < 3:
        raise ValueError(f'need at least 3 points to fit, got {lx.size}')
    return lx, ly


def _odr_line(lx, ly, beta0=None):
    """Slope and intercept of the ODR line through (lx, ly)."""
    if beta0 is None:
        ols = linregress(lx, ly)
        beta0 = [ols.slope, ols.intercept]
    slope, intercept = odr.ODR(odr.Data(lx, ly), _MODEL, beta0=beta0).run().beta
    return slope, intercept


def fit_power_law(x, y):
    """Fit y = prefactor * x**exponent. Uses only pairs where both are positive.

    Returns a dict: exponent, prefactor, r (Pearson, log-log), n, rmse_fold
    (exp of the RMS log residual, i.e. the typical fold error of the fit).
    """
    lx, ly = _log_pairs(x, y)
    slope, intercept = _odr_line(lx, ly)
    resid = ly - (slope * lx + intercept)
    return dict(exponent=slope, prefactor=np.exp(intercept),
                r=pearsonr(lx, ly)[0], n=int(lx.size),
                rmse_fold=float(np.exp(np.sqrt(np.mean(resid ** 2)))))


def bootstrap_power_law(x, y, n_boot=1000, ci=95, rng=None):
    """Bootstrap the power-law fit by resampling (x, y) pairs with replacement.

    Returns a dict: exponent_se, exponent_lo, exponent_hi, prefactor_lo,
    prefactor_hi (percentile interval at `ci` percent) and n_boot.
    """
    rng = np.random.default_rng(rng)
    lx, ly = _log_pairs(x, y)
    beta0 = _odr_line(lx, ly)
    n = lx.size
    slopes = np.empty(n_boot)
    intercepts = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, n)
        slopes[i], intercepts[i] = _odr_line(lx[idx], ly[idx], beta0)
    q = [(100 - ci) / 2, 100 - (100 - ci) / 2]
    e_lo, e_hi = np.percentile(slopes, q)
    i_lo, i_hi = np.percentile(intercepts, q)
    return dict(exponent_se=float(slopes.std(ddof=1)),
                exponent_lo=e_lo, exponent_hi=e_hi,
                prefactor_lo=np.exp(i_lo), prefactor_hi=np.exp(i_hi),
                n_boot=n_boot)


def fit_all(mammals, livestock, traits=FIT_TRAITS, n_boot=1000, ci=95, seed=0):
    """Fit each trait vs. adult mass for wild mammals, livestock and both combined.

    With n_boot > 0, adds bootstrap intervals. Each (trait, subset) gets its own
    random stream derived from `seed`, so results don't depend on fit order.
    """
    subsets = {'wild': mammals, 'livestock': livestock,
               'combined': pd.concat([mammals, livestock], ignore_index=True)}
    rows = []
    for i, trait in enumerate(traits):
        for j, (name, d) in enumerate(subsets.items()):
            row = dict(trait=trait, subset=name,
                       **fit_power_law(d[s.ADULT_MASS], d[trait]))
            if n_boot:
                row.update(bootstrap_power_law(d[s.ADULT_MASS], d[trait], n_boot, ci,
                                               rng=[seed, i, j]))
            rows.append(row)
    return pd.DataFrame(rows)


TRAIT_NAMES = {
    s.NEONATE_MASS: 'Neonate mass (g)',
    s.LITTER_SIZE: 'Litter size',
    s.LITTERS_PER_YEAR: 'Litters per year',
    s.YOUNG_PER_YEAR: 'Young per year',
    s.YOUNG_MASS_RATE: 'Young mass rate (g/yr)',
}


def fits_markdown(fits, ci=95):
    """Markdown table of fits: Y = prefactor * (adult mass in g)^exponent."""
    lines = [
        f'Power-law fits Y = a · M^b of each trait vs. adult body mass M (g), by '
        f'orthogonal distance regression on log-log data. Brackets: {ci}% bootstrap '
        f'interval ({int(fits.n_boot.iloc[0])} resamples of species/breeds). '
        'Fold error: typical (RMS) fold deviation of points from the fit.',
        '',
        '| Trait | Data | N | Exponent b | Prefactor a | R | Fold error |',
        '|---|---|---:|---|---|---:|---:|',
    ]
    for _, f in fits.iterrows():
        lines.append(
            f'| {TRAIT_NAMES.get(f.trait, f.trait)} | {f.subset} | {f.n} '
            f'| {f.exponent:.3f} [{f.exponent_lo:.3f}, {f.exponent_hi:.3f}] '
            f'| {f.prefactor:.3g} [{f.prefactor_lo:.3g}, {f.prefactor_hi:.3g}] '
            f'| {f.r:.2f} | {f.rmse_fold:.2f} |')
    return '\n'.join(lines) + '\n'
