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
