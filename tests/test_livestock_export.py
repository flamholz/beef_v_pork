"""Ranking livestock breeds against the wild-mammal trend."""
import numpy as np
import pandas as pd
import pytest

from lifehist import schema as s
from lifehist.livestock_export import derived_cols, rank_breeds, round_sig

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


def test_round_sig_two_figures():
    d = pd.DataFrame({'x': [47906.25, 0.012345, -3.456, 0.0, np.nan],
                      'y': [56250.0, 1.234, 145.0, 2.0, 3.0]})
    r = round_sig(d, ['x'])
    assert r.x.tolist()[:4] == [48000.0, 0.012, -3.5, 0.0] and np.isnan(r.x.iloc[4])
    assert r.y.tolist() == d.y.tolist()


def test_only_derived_columns_rounded():
    out = rank_breeds(breeds([('Cattle', 'a', 56250.0, 1234.5)]), TAX, TRENDS)
    cols = derived_cols(out)
    assert {'ratio_vs_phylo_RMA', 'ratio_vs_ODR', 'log10_ratio_vs_phylo_RMA',
            s.YOUNG_MASS_RATE} <= set(cols)
    assert not set(cols) & set(s.MEASURED)
    r = round_sig(out, cols).iloc[0]
    assert r[s.ADULT_MASS] == 56250.0 and r[s.YOUNG_MASS_RATE] == 1200.0


def test_qc_flags():
    from lifehist.livestock_export import qc_flags
    d = pd.DataFrame({
        s.ID: list('abcde'), s.GROUP: ['Sheep'] * 4 + ['Goat'],
        'country': ['T', 'T', 'T', 'U', 'T'],
        s.INTERBIRTH_INTERVAL: [365, 365, 365, 365, 365],
        s.NEONATE_MASS: [4000, 4000, 4000, 9000, 4000],
        s.LITTER_SIZE: [1, 1, 1, 1, 1],
        s.ADULT_MASS: [60000] * 5,
    })
    flags = qc_flags(d, {'template_interval_min_breeds': 3, 'max_litter_mass_fraction': 0.14})
    # a-c: 3 Turkish sheep share 365 d; d: 9 kg lamb is 15% of a 60 kg ewe; e: one goat.
    assert flags.tolist() == ['template_interval'] * 3 + ['heavy_litter', '']
