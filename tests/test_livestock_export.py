"""Ranking livestock breeds against the wild-mammal trend."""
import numpy as np
import pandas as pd
import pytest

from lifehist import schema as s
from lifehist.livestock_export import rank_breeds

TAX = {'Cattle': dict(order='Artiodactyla', family='Bovidae', genus='Bos', binomial='Bos taurus'),
       'Goat': dict(order='Artiodactyla', family='Bovidae', genus='Capra', binomial='Capra hircus'),
       'Pig': dict(order='Artiodactyla', family='Suidae', genus='Sus', binomial='Sus scrofa')}
TRENDS = [('phylo. RMA', 1.0, 1.0), ('ODR', 2.0, 1.0)]  # prediction = mass, 2 * mass


def breeds(rows):
    """rows: (group, breed, adult mass, young mass rate)."""
    d = pd.DataFrame(rows, columns=[s.GROUP, 'breed', s.ADULT_MASS, s.YOUNG_MASS_RATE])
    d[s.ID] = d[s.GROUP] + '|X|' + d.breed
    d['country'] = 'X'
    return d


def test_ratios_and_taxonomy():
    out = rank_breeds(breeds([('Cattle', 'a', 100.0, 50.0)]), TAX, TRENDS)
    r = out.iloc[0]
    assert r.family == 'Bovidae' and r.binomial == 'Bos taurus'
    assert r['ratio_vs_phylo_RMA'] == pytest.approx(0.5)
    assert r['ratio_vs_ODR'] == pytest.approx(0.25)
    assert r['log10_ratio_vs_phylo_RMA'] == pytest.approx(np.log10(0.5))


def test_grouped_by_family_then_species_then_breed_ratio():
    out = rank_breeds(breeds([
        ('Cattle', 'c_low', 100.0, 10.0),   # ratio 0.1
        ('Cattle', 'c_high', 100.0, 90.0),  # 0.9
        ('Goat', 'g', 100.0, 60.0),         # 0.6: goats' median beats cattle's 0.5
        ('Pig', 'p', 100.0, 30.0),          # 0.3: Suidae median < Bovidae median 0.6
        ('Pig', 'p_none', 100.0, np.nan),   # no young mass rate: dropped
    ]), TAX, TRENDS)
    assert out.breed.tolist() == ['g', 'c_high', 'c_low', 'p']


def test_missing_taxonomy_or_trend_rejected():
    d = breeds([('Sheep', 's', 100.0, 50.0)])
    with pytest.raises(ValueError, match='fao_taxonomy'):
        rank_breeds(d, TAX, TRENDS)
    with pytest.raises(ValueError, match='rank by'):
        rank_breeds(breeds([('Pig', 'p', 1.0, 1.0)]), TAX, [('ODR', 1.0, 1.0)])
