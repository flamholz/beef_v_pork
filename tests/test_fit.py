"""Power-law fit recovers known parameters."""
import numpy as np
import pytest

from lifehist.fit import fit_power_law


def test_exact_power_law():
    x = np.logspace(0, 6, 50)
    r = fit_power_law(x, 0.08 * x ** 0.75)
    assert r['exponent'] == pytest.approx(0.75)
    assert r['prefactor'] == pytest.approx(0.08)
    assert r['r'] == pytest.approx(1.0)
    assert r['rmse_fold'] == pytest.approx(1.0)
    assert r['n'] == 50


def test_ignores_nonpositive_and_nan():
    x = np.array([1, 10, 100, 1000, 0, np.nan, 5.0])
    y = np.array([2, 20, 200, 2000, 5, 5, -1.0])
    r = fit_power_law(x, y)
    assert r['n'] == 4
    assert r['exponent'] == pytest.approx(1.0)


def test_too_few_points():
    with pytest.raises(ValueError):
        fit_power_law([1, 2], [1, 2])


def noisy_power_law(n=300, exponent=0.75, prefactor=0.08, noise=0.3, seed=1):
    rng = np.random.default_rng(seed)
    x = np.exp(rng.uniform(0, 12, n))
    y = prefactor * x ** exponent * np.exp(rng.normal(0, noise, n))
    return x, y


def test_bootstrap_interval_covers_truth_and_estimate():
    from lifehist.fit import bootstrap_power_law
    x, y = noisy_power_law()
    est = fit_power_law(x, y)
    b = bootstrap_power_law(x, y, n_boot=300, rng=0)
    assert b['exponent_lo'] < 0.75 < b['exponent_hi']
    assert b['exponent_lo'] < est['exponent'] < b['exponent_hi']
    assert b['prefactor_lo'] < est['prefactor'] < b['prefactor_hi']
    assert 0 < b['exponent_se'] < 0.05


def test_bootstrap_reproducible_and_narrows_with_more_data():
    from lifehist.fit import bootstrap_power_law
    x, y = noisy_power_law()
    assert bootstrap_power_law(x, y, 100, rng=7) == bootstrap_power_law(x, y, 100, rng=7)
    small = bootstrap_power_law(*noisy_power_law(n=50), n_boot=300, rng=0)
    big = bootstrap_power_law(*noisy_power_law(n=2000), n_boot=300, rng=0)
    assert big['exponent_se'] < small['exponent_se']


def test_fits_markdown_has_one_row_per_fit():
    import pandas as pd
    from lifehist.fit import fits_markdown
    fits = pd.DataFrame([dict(trait='litter_size', subset='wild', n=10, exponent=-0.06,
                              exponent_lo=-0.07, exponent_hi=-0.05, prefactor=2.7,
                              prefactor_lo=2.5, prefactor_hi=2.9, r=-0.3, rmse_fold=1.9,
                              n_boot=1000)])
    md = fits_markdown(fits)
    assert '| Litter size | wild | 10 | -0.060 [-0.070, -0.050] | 2.7 [2.5, 2.9]' in md
    assert '1000 resamples' in md
