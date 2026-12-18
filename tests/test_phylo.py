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


UPHAM = pd.DataFrame({
    'Species_Name': ['Sapajus_apella', 'Sus_scrofa', 'Mus_musculus'],
    'tiplabel': ['Sapajus_apella_CEBIDAE_PRIMATES', 'Sus_scrofa_SUIDAE_CETARTIODACTYLA',
                 'Mus_musculus_MURIDAE_RODENTIA'],
    'MSW3_sciName_matched': ['Cebus_apella', 'Sus_scrofa', 'Mus_musculus'],
})


def tips_for_matching():
    return pd.DataFrame({
        'tip': ['Sapajus apella', 'Cebus apella', 'Sus scrofa', 'Sus scrofa (domestic)',
                'Nonexistus fakeus'],
        'order': 'O', 'family': 'F', 'genus': 'G',
        'source': ['wild', 'wild', 'wild', 'livestock', 'wild'],
        s.ADULT_MASS: [2000.0, 8000.0, 1e5, 2e5, 5.0],
        **{c: [1.0, 4.0, 2.0, 3.0, 1.0] for c in phylo.FIT_TRAITS},
    })


def test_match_upham_by_name_and_old_name_merging_duplicates():
    matched, unmatched = phylo.match_upham(tips_for_matching(), UPHAM)
    assert unmatched == ['Nonexistus fakeus']
    m = matched.set_index('tip')
    # Current name and 2005 name map to the same tip: merged by geometric mean.
    row = m.loc['Sapajus apella / Cebus apella']
    assert row.tree_tip == 'Sapajus_apella_CEBIDAE_PRIMATES'
    assert row[s.ADULT_MASS] == pytest.approx(4000)
    assert row[s.NEONATE_MASS] == pytest.approx(2.0)
    # Wild and domestic pigs share a tree tip but stay separate.
    assert m.loc['Sus scrofa', 'tree_tip'] == m.loc['Sus scrofa (domestic)', 'tree_tip']
    assert not m.loc['Sus scrofa', 'domestic'] and m.loc['Sus scrofa (domestic)', 'domestic']
    assert len(matched) == 3


def balanced_newick(depth, prefix='T'):
    """Ultrametric balanced binary tree with 2**depth tips, unit branch lengths."""
    def build(level, name):
        if level == depth:
            return f'{prefix}{name}'
        return f'({build(level + 1, name + "0")}:1,{build(level + 1, name + "1")}:1)'
    return build(0, '') + ';'


@pytest.mark.skipif(shutil.which('Rscript') is None, reason='R not installed')
def test_r_script_with_published_tree_and_domestic_tip(tmp_path):
    rng = np.random.default_rng(5)
    tree_path = tmp_path / 'tree.tre'
    tree_path.write_text(f'#NEXUS\nbegin trees;\ntree t = {balanced_newick(6)}\nend;\n')
    labels = [f'T{i:06b}' for i in range(64)]
    lm = rng.uniform(0, 14, 64)
    tips = pd.DataFrame({'tip': labels, 'order': 'O', 'family': 'F', 'genus': 'G',
                         'source': 'wild', 'tree_tip': labels, 'domestic': False,
                         'adult_mass_g': np.exp(lm),
                         'trait': np.exp(-2 + 0.75 * lm + rng.normal(0, 0.2, 64))})
    dom = tips.iloc[[0]].assign(tip='T000000 (domestic)', source='livestock', domestic=True,
                                adult_mass_g=np.exp(lm[0] + 0.5),
                                trait=np.exp(-2 + 0.75 * (lm[0] + 0.5)))
    tips = pd.concat([tips, dom], ignore_index=True)
    tips_path, out = tmp_path / 'tips.csv', tmp_path / 'fits.csv'
    tips.to_csv(tips_path, index=False)
    subprocess.run(['Rscript', os.path.join(REPO_DIR, 'scripts', 'phylo_fit.R'),
                    str(tips_path), 'trait', str(out), str(tree_path), '0.01'],
                   check=True, capture_output=True)
    fits = pd.read_csv(out).set_index('subset')
    assert (fits.tree == 'upham2019').all()
    assert fits.loc['wild', 'n'] == 64 and fits.loc['wild + livestock', 'n'] == 65
    for col in ['ols_slope', 'pgls_slope', 'rma_slope', 'prma_slope']:
        assert fits.loc['wild + livestock', col] == pytest.approx(0.75, abs=0.05), col
