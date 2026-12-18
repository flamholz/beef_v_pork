"""Tip table for the phylogenetic fits, and the R fitting script end to end."""
import os
import shutil
import subprocess

import numpy as np
import pandas as pd
import pytest

from conftest import REPO_DIR
from lifehist import phylo
from lifehist import schema as s

TAXONOMY = {'Pig': dict(order='Artiodactyla', family='Suidae', genus='Sus',
                        binomial='Sus scrofa')}


def wild(**cols):
    d = pd.DataFrame({s.ID: ['Sus scrofa', 'Mus musculus'], 'order': ['Artiodactyla', 'Rodentia'],
                      'family': ['Suidae', 'Muridae'], 'genus': ['Sus', 'Mus'],
                      s.ADULT_MASS: [1e5, 20.0]})
    for c in phylo.TIP_COLS[6:]:
        d[c] = cols.get(c, [1.0, 2.0])
    return d


def pigs():
    return pd.DataFrame({s.GROUP: ['Pig'] * 3, s.ADULT_MASS: [1e5, 4e5, np.nan],
                         s.NEONATE_MASS: [1000.0, 4000.0, 5.0], s.LITTER_SIZE: [10.0, np.nan, 0.0],
                         s.LITTERS_PER_YEAR: [2.0, 2.0, 2.0], s.YOUNG_PER_YEAR: [20.0, 20.0, 20.0],
                         s.YOUNG_MASS_RATE: [2e4, 8e4, 1e2]})


def test_livestock_tip_is_geometric_mean_over_breeds():
    t = phylo.livestock_tips(pigs(), TAXONOMY).iloc[0]
    assert t.tip == 'Sus scrofa (domestic)'
    assert (t.order, t.family, t.genus) == ('Artiodactyla', 'Suidae', 'Sus')
    assert t[s.ADULT_MASS] == pytest.approx(2e5)          # sqrt(1e5 * 4e5), NaN ignored
    assert t[s.LITTER_SIZE] == pytest.approx(10.0)        # zero ignored
    assert t.n_breeds == 3


def test_tip_table_keeps_wild_and_domestic_forms_apart():
    tips = phylo.tip_table(wild(), pigs(), TAXONOMY)
    assert tips.tip.tolist() == ['Sus scrofa', 'Mus musculus', 'Sus scrofa (domestic)']
    assert tips.source.tolist() == ['wild', 'wild', 'livestock']


def test_tip_table_rejects_missing_taxonomy():
    w = wild()
    w.loc[1, 'family'] = np.nan
    with pytest.raises(ValueError, match='taxonomy'):
        phylo.tip_table(w, pigs(), TAXONOMY)


@pytest.mark.skipif(shutil.which('Rscript') is None, reason='R not installed')
def test_r_script_recovers_known_slope(tmp_path):
    rng = np.random.default_rng(3)
    rows = []
    for o in range(4):                     # 4 orders x 3 families x 3 genera x 3 species
        for f in range(3):
            for g in range(3):
                for sp in range(3):
                    lm = rng.uniform(0, 14)
                    rows.append(dict(tip=f'G{o}{f}{g} s{sp}', order=f'O{o}', family=f'F{o}{f}',
                                     genus=f'G{o}{f}{g}', source='wild', adult_mass_g=np.exp(lm),
                                     trait=np.exp(-2 + 0.75 * lm + rng.normal(0, 0.2))))
    tips = pd.DataFrame(rows)
    tips.loc[0, 'source'] = 'livestock'
    tips_path, out = tmp_path / 'tips.csv', tmp_path / 'fits.csv'
    tips.to_csv(tips_path, index=False)
    subprocess.run(['Rscript', os.path.join(REPO_DIR, 'scripts', 'phylo_fit.R'),
                    str(tips_path), 'trait', str(out)], check=True, capture_output=True)
    fits = pd.read_csv(out).set_index('subset')
    assert list(fits.index) == ['wild', 'wild + livestock']
    f = fits.loc['wild + livestock']
    assert f.n == len(tips)
    for col in ['ols_slope', 'pgls_slope', 'rma_slope', 'prma_slope']:
        assert f[col] == pytest.approx(0.75, abs=0.03), col
    assert 0 <= f.pgls_lambda <= 1
