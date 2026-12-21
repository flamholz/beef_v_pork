"""Checks on the pipeline outputs in results/. Run by snakemake's check_outputs rule.

Skipped when results/ hasn't been built (e.g. a plain `pytest` on a fresh clone).
"""
import os

import numpy as np
import pandas as pd
import pytest

from lifehist import schema as s

from conftest import REPO_DIR

pytestmark = pytest.mark.outputs
RESULTS = os.path.join(REPO_DIR, 'results')


def load(rel):
    path = os.path.join(RESULTS, rel)
    if not os.path.exists(path):
        pytest.skip(f'{rel} not built; run snakemake')
    return pd.read_csv(path)


@pytest.fixture(scope='module')
def mammals():
    return load('derived/mammals.csv')


@pytest.fixture(scope='module')
def livestock():
    return load('derived/livestock.csv')


@pytest.fixture(scope='module')
def fits():
    return load('fits.csv')


@pytest.fixture(params=['mammals', 'livestock'])
def table(request, mammals, livestock):
    return {'mammals': mammals, 'livestock': livestock}[request.param]


def test_record_ids_unique(table):
    assert table[s.ID].is_unique


def test_all_values_positive(table):
    for col in s.MEASURED + s.DERIVED:
        vals = table[col].dropna()
        assert (vals > 0).all(), col
        assert np.isfinite(vals).all(), col


def test_neonate_lighter_than_adult(table, cfg):
    ratio = (table[s.NEONATE_MASS] / table[s.ADULT_MASS]).dropna()
    assert (ratio < cfg['filters']['max_neonate_to_adult_ratio']).all()


def test_livestock_neonate_at_most_a_third(livestock, cfg):
    ratio = (livestock[s.NEONATE_MASS] / livestock[s.ADULT_MASS]).dropna()
    assert (ratio < cfg['filters']['max_neonate_to_adult_ratio_livestock']).all()


def test_litter_sizes_plausible(table, cfg):
    assert (table[s.LITTER_SIZE].dropna() <= cfg['filters']['max_litter_size']).all()


def test_derived_consistent(table):
    np.testing.assert_allclose(table[s.YOUNG_PER_YEAR],
                               table[s.LITTER_SIZE] * table[s.LITTERS_PER_YEAR])
    np.testing.assert_allclose(table[s.YOUNG_MASS_RATE],
                               table[s.NEONATE_MASS] * table[s.YOUNG_PER_YEAR])


def test_livestock_species_and_limits(livestock, cfg):
    assert set(livestock[s.GROUP]) == set(cfg['fao']['species'])
    for sp, max_ls in cfg['filters']['max_litter_size_by_species'].items():
        ls = livestock.loc[livestock[s.GROUP] == sp, s.LITTER_SIZE].dropna()
        assert (ls <= max_ls).all(), sp
    for sp, gestation in cfg['fao_gestation_d'].items():
        iv = livestock.loc[livestock[s.GROUP] == sp, s.INTERBIRTH_INTERVAL].dropna()
        assert (iv > gestation + cfg['filters']['min_rebreed_d'][sp]).all(), sp


def test_livestock_adult_mass_follows_config(livestock, cfg):
    # sex_mean: mean of both sexes where both are reported; female: female's weight.
    mode = cfg['fao']['adult_mass']
    src = livestock.loc[livestock[s.ADULT_MASS].notna(), 'adult_mass_source']
    allowed = {'female', 'male'} | ({'sex_mean'} if mode == 'sex_mean' else set())
    assert set(src) <= allowed
    assert (src == mode).mean() > 0.8


def test_mammals_placental_only(mammals):
    from lifehist.merge import METATHERIAN_ORDERS
    assert not mammals['order'].isin(METATHERIAN_ORDERS).any()


def test_wild_source_follows_config(mammals, cfg):
    expected = {'ernest': {'ernest'},
                'anage_pantheria': {'anage', 'pantheria', 'both'}}[cfg['wild']['source']]
    assert set(mammals.source) <= expected


def test_merge_keeps_values_present_in_either_database(mammals, cfg):
    """Regression test for the old merge, which dropped PanTHERIA values for
    species also in AnAge: a merged value is missing only if both are."""
    if cfg['wild']['source'] != 'anage_pantheria':
        pytest.skip('wild data is not the AnAge/PanTHERIA merge')
    a = load('clean/anage.csv').set_index(s.ID)
    p = load('clean/pantheria.csv').set_index(s.ID)
    both = mammals[mammals.source == 'both']   # looked up by their original names
    for col in s.MEASURED:
        either = (a.loc[both.anage_name, col].notna().values
                  | p.loc[both.pantheria_name, col].notna().values)
        assert (both[col].notna().values == either).all(), col


@pytest.mark.parametrize('species, lo, hi', [
    ('Mus musculus', 20, 80),       # house mouse: ~6 pups x ~5-10 litters/yr
    ('Rattus norvegicus', 15, 60),
    ('Sus scrofa', 5, 15),          # wild boar: ~5-7 piglets x ~1.5 litters/yr
    ('Homo sapiens', 0.2, 0.6),     # not in Ernest 2003
    ('Pan troglodytes', 0.15, 0.4),  # chimpanzee: 1 young every ~4-6 yr
])
def test_known_young_per_year(mammals, species, lo, hi):
    m = mammals.set_index(s.ID)
    if species not in m.index:
        pytest.skip(f'{species} not in the wild data')
    v = m.loc[species, s.YOUNG_PER_YEAR]
    assert lo < v < hi


def test_livestock_young_per_year_medians(livestock):
    med = livestock.groupby(s.GROUP)[s.YOUNG_PER_YEAR].median()
    assert 0.7 < med['Cattle'] < 1.2
    assert 1.0 < med['Sheep'] < 3.0
    assert 1.0 < med['Goat'] < 3.0
    assert 10 < med['Pig'] < 30


def test_fits_scaling_signs(fits):
    f = fits.set_index(['trait', 'subset'])
    # Big wild mammals produce fewer young per year; a non-negative exponent
    # here is the signature of the old divide-instead-of-multiply bug.
    assert f.loc[(s.YOUNG_PER_YEAR, 'wild'), 'exponent'] < 0
    assert f.loc[(s.LITTERS_PER_YEAR, 'wild'), 'exponent'] < 0
    # Neonate mass scales roughly in proportion to adult mass.
    assert 0.8 < f.loc[(s.NEONATE_MASS, 'combined'), 'exponent'] < 1.1
    assert 0.5 < f.loc[(s.YOUNG_MASS_RATE, 'combined'), 'exponent'] < 1.0


def test_bootstrap_intervals_bracket_estimates(fits):
    assert (fits.exponent_lo <= fits.exponent).all() and (fits.exponent <= fits.exponent_hi).all()
    assert (fits.prefactor_lo <= fits.prefactor).all() and (fits.prefactor <= fits.prefactor_hi).all()
    assert (fits.exponent_se > 0).all()


def test_no_species_counted_under_two_names(mammals, cfg):
    """Regression test: AnAge (current) and PanTHERIA (2005) names for one species
    used to become two records. No two records may share an Upham et al. tip.
    Ernest 2003 uses pre-2005 names, so the same applies to it."""
    upham = pd.read_csv(os.path.join(REPO_DIR, cfg['upham2019']['taxonomy']))
    by_name = set(upham.Species_Name)
    has = upham.MSW3_sciName_matched.notna()
    by_msw3 = dict(zip(upham.MSW3_sciName_matched[has], upham.Species_Name[has]))
    names = mammals[s.ID].str.replace(' ', '_')
    canon = pd.Series([n if n in by_name else by_msw3.get(n) for n in names]).dropna()
    assert canon.is_unique, canon[canon.duplicated()].tolist()[:5]
    if cfg['wild']['source'] != 'anage_pantheria':
        return
    for pair in [('Sapajus apella', 'Cebus apella'),
                 ('Callospermophilus lateralis', 'Spermophilus lateralis')]:
        assert pair[0] in mammals[s.ID].values and pair[1] not in mammals[s.ID].values


def test_all_fits_table_complete(cfg):
    path = os.path.join(REPO_DIR, 'tables', 'all_fits.csv')
    if not os.path.exists(path):
        pytest.skip('tables/all_fits.csv not built')
    t = pd.read_csv(path)
    from lifehist.fit import FIT_TRAITS
    for trait in FIT_TRAITS:
        d = t[t.trait == trait]
        assert len(d[d.method == 'ODR']) == 3
        assert set(d.tree) == {'none', 'upham2019'}
        assert len(d[d.tree == 'upham2019']) == 2 * 4   # 2 subsets x 4 methods
    assert t.prefactor.gt(0).all() and t.exponent.notna().all()
    ci = t.exponent_lo.notna()
    assert (t.exponent_lo[ci] <= t.exponent[ci]).all() and (t.exponent[ci] <= t.exponent_hi[ci]).all()


def test_livestock_export_ranked(livestock, cfg):
    path = os.path.join(REPO_DIR, 'tables', 'livestock_breeds_vs_wild_trend.csv')
    if not os.path.exists(path):
        pytest.skip('livestock export not built; run snakemake')
    out = pd.read_csv(path)
    has_rate = (livestock[s.ADULT_MASS] > 0) & (livestock[s.YOUNG_MASS_RATE] > 0)
    assert sorted(out[s.ID]) == sorted(livestock.loc[has_rate, s.ID])
    assert set(out[s.GROUP]) == set(cfg['fao']['species'])
    key = 'ratio_vs_phylo_RMA'
    assert (out[key] > 0).all()
    # Each species is one contiguous block, breeds sorted by ratio within it.
    blocks = out[s.GROUP].ne(out[s.GROUP].shift()).cumsum()
    assert blocks.nunique() == out[s.GROUP].nunique()
    for _, g in out.groupby(s.GROUP):
        assert g[key].is_monotonic_decreasing


def test_gleam_reference(cfg):
    path = os.path.join(RESULTS, 'gleam.csv')
    if not os.path.exists(path):
        pytest.skip('results/gleam.csv not built; run snakemake')
    g = pd.read_csv(path, keep_default_na=False, na_values=[''])
    counts = g.groupby(['species', 'system']).size().to_dict()
    # GLEAM 2.0 S1: 10 dairy regions, 9 beef (no Russian beef herd), 9 backyard
    # and 9 intermediate pig regions (none for North America), 10 industrial.
    assert counts == {('Cattle', 'beef'): 9, ('Cattle', 'dairy'): 10, ('Pig', 'backyard'): 9,
                      ('Pig', 'industrial'): 10, ('Pig', 'intermediate'): 9}
    assert 'North America' in set(g.region)
    lo, hi = g.young_mass_rate_lo_g_per_yr, g.young_mass_rate_hi_g_per_yr
    assert (lo > 0).all() and (lo <= hi).all()
    cattle = g[g.species == 'Cattle']
    assert (lo[cattle.index] == hi[cattle.index]).all()
    assert cattle.parturitions_per_yr.between(0.5, 1).all()
    assert g.loc[g.species == 'Pig', 'litter_size_lo'].eq(cfg['gleam']['pig_litter_size'][0]).all()


def test_vetted_reference(cfg):
    v = load('vetted_livestock.csv').set_index('record_id')
    assert v.species.value_counts().to_dict() == {'Cattle': 12, 'Pig': 2, 'Rabbit': 1}
    assert (v[s.YOUNG_MASS_RATE] > 0).all()
    # Ratios to the wild phylogenetic RMA trend (female masses throughout),
    # checked by hand: USDA MARC cows ~1.7-1.9, Danish and Irish sows ~4.6-5.0,
    # French does ~9.2 (9.9 born alive x 54.6/8.0 litters x 58 g at 3952 g).
    if cfg['wild']['source'] != 'ernest':
        pytest.skip('expected ratios are for the Ernest 2003 trend')
    t = load('../tables/all_fits.csv')
    r = t[(t.trait == s.YOUNG_MASS_RATE) & (t.subset == 'wild') & (t.tree == 'upham2019')
          & (t.method == 'phylo. RMA')].iloc[0]
    assert (r.prefactor, r.exponent) == (pytest.approx(0.6649, abs=1e-4),
                                         pytest.approx(0.7803, abs=1e-4))
    ratio = v[s.YOUNG_MASS_RATE] / (r.prefactor * v[s.ADULT_MASS] ** r.exponent)
    assert ratio['marc5_hereford'] == pytest.approx(1.85, abs=0.01)
    assert ratio['marc1_jersey'] == pytest.approx(1.85, abs=0.01)
    assert ratio['dk_danbred'] == pytest.approx(5.04, abs=0.01)
    assert ratio['ie_lw_lr'] == pytest.approx(4.62, abs=0.01)
    assert ratio['fr_renaceb'] == pytest.approx(9.20, abs=0.01)
