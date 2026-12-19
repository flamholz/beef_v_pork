"""Per-database preprocessing on small synthetic raw tables."""
import copy

import numpy as np
import pandas as pd
import pytest

from lifehist import preprocess as pp
from lifehist import schema as s


def anage_raw(rows):
    cols = ['Class', 'Order', 'Family', 'Genus', 'Species', 'Data quality',
            'Adult weight (g)', 'Body mass (g)', 'Birth weight (g)', 'Litter/Clutch size',
            'Litters/Clutches per year', 'Inter-litter/Interbirth interval']
    return pd.DataFrame(rows, columns=cols)


def test_anage_row_filters_and_columns(cfg):
    raw = anage_raw([
        ['Mammalia', 'Rodentia', 'Muridae', 'Mus ', ' musculus', 'high', 20, 25, 1, 6, 5, 25],
        ['Mammalia', 'Rodentia', 'Muridae', 'Mus', 'spretus', 'low', 15, 25, 1, 6, 5, 25],
        ['Aves', 'X', 'Y', 'Gallus', 'gallus', 'high', 2000, np.nan, 40, 5, 3, np.nan],
    ])
    clean, log = pp.preprocess_anage(raw, cfg)
    # whitespace stripped; "Data quality" (longevity only) does not drop rows
    assert clean[s.ID].tolist() == ['Mus musculus', 'Mus spretus']
    row = clean.iloc[0]
    assert row[s.ADULT_MASS] == 20                          # Adult weight, not Body mass
    assert row[s.LITTERS_PER_YEAR_REPORTED] == 5
    assert row[s.INTERBIRTH_INTERVAL] == 25
    assert log.to_frame().rule.tolist() == ['not a mammal']


def test_anage_keeps_short_interbirth_intervals(cfg):
    # Voles really do give birth every ~17-20 days; only FAO intervals are filtered.
    raw = anage_raw([['Mammalia', 'Rodentia', 'Cricetidae', 'Microtus', 'agrestis',
                      'high', 40, np.nan, 2, 5, np.nan, 18]])
    clean, _ = pp.preprocess_anage(raw, cfg)
    assert clean[s.INTERBIRTH_INTERVAL][0] == 18


def test_pantheria_missing_code_and_neonate_filter(cfg, tmp_path):
    cols = ['MSW05_Order', 'MSW05_Family', 'MSW05_Genus', 'MSW05_Species', 'MSW05_Binomial',
            '5-1_AdultBodyMass_g', '5-3_NeonateBodyMass_g', '15-1_LitterSize',
            '16-1_LittersPerYear', '14-1_InterbirthInterval_d']
    path = tmp_path / 'p.txt'
    pd.DataFrame([['A', 'B', 'C', 'd', 'C d', 100, -999, 2, -999, 50],
                  ['A', 'B', 'E', 'f', 'E f', 100, 95, 0, 1, 50]],
                 columns=cols).to_csv(path, sep='\t', index=False)
    clean, log = pp.preprocess_pantheria(pp.read_pantheria(path), cfg)
    assert np.isnan(clean[s.NEONATE_MASS][0])              # -999 read as missing
    assert np.isnan(clean[s.LITTERS_PER_YEAR_REPORTED][0])
    assert np.isnan(clean[s.NEONATE_MASS][1]) and np.isnan(clean[s.ADULT_MASS][1])
    assert np.isnan(clean[s.LITTER_SIZE][1])               # zero -> NaN
    assert set(log.to_frame().rule) == {'nonpositive', 'neonate >= 0.9 x adult'}


def test_ernest_columns_missing_code_and_blank_rows(cfg, tmp_path):
    cols = ['order', 'family', 'Genus', 'species', 'mass(g)', 'gestation(mo)', 'newborn(g)',
            'weaning(mo)', 'wean mass(g)', 'AFR(mo)', 'max. life(mo)', 'litter size',
            'litters/year', 'refs']
    path = tmp_path / 'e.txt'
    pd.DataFrame([['Rodentia', 'Muridae', 'Mus', 'musculus ', 18, 0.65, 1.2, 0.7, 7, 1.6,
                   48, 6, 5.5, '"1,2"'],
                  ['Carnivora', 'Canidae', 'Canis', 'lupus', 34875, 2.1, 418.6, 1.5, -999, 22,
                   240, 4.82, -999, '3'],
                  [None] * 14],
                 columns=cols).to_csv(path, sep='\t', index=False)
    clean, log = pp.preprocess_ernest(pp.read_ernest(path), cfg)
    assert clean[s.ID].tolist() == ['Mus musculus', 'Canis lupus']   # blank row dropped
    mus = clean.iloc[0]
    assert (mus[s.ADULT_MASS], mus[s.NEONATE_MASS], mus[s.LITTER_SIZE],
            mus[s.LITTERS_PER_YEAR_REPORTED]) == (18, 1.2, 6, 5.5)
    assert clean[s.INTERBIRTH_INTERVAL].isna().all()               # Ernest has none
    assert np.isnan(clean[s.LITTERS_PER_YEAR_REPORTED][1])          # -999 read as missing
    assert (clean[s.GROUP] == s.WILD).all() and clean.order.tolist() == ['Rodentia', 'Carnivora']


FAO_COLS = ['Specie', 'Country', 'Breed/Most common name', 'Weight males', 'Weight females',
            'Birth weight males', 'Birth weight females', 'Litter size AVG',
            'Parturition interval (day) AVG']


def fao(rows):
    return pd.DataFrame(rows, columns=FAO_COLS)


def with_mass(cfg, mode):
    c = copy.deepcopy(cfg)
    c['fao']['adult_mass'] = mode
    return c


def test_fao_species_and_units(cfg):
    clean, _ = pp.preprocess_fao(fao([
        ['Pig', 'X', 'A', 200, 150, 1.4, 1.2, 12, 160],
        ['Horse', 'X', 'B', 500, 450, 50, 50, 1, 365],
    ]), with_mass(cfg, 'female'))
    assert clean[s.GROUP].tolist() == ['Pig']
    row = clean.iloc[0]
    assert row[s.ID] == 'Pig|X|A'
    assert row[s.ADULT_MASS] == 150_000                     # female weight, kg -> g
    assert row.adult_mass_source == 'female'
    assert row[s.NEONATE_MASS] == pytest.approx(1300)       # mean of both sexes, in g
    assert row[s.LITTER_SIZE] == 12                         # pigs may exceed 10
    assert row[s.INTERBIRTH_INTERVAL] == 160
    assert np.isnan(row[s.LITTERS_PER_YEAR_REPORTED])


def test_fao_sex_mean_adult_mass(cfg):
    clean, _ = pp.preprocess_fao(fao([
        ['Pig', 'X', 'A', 200, 150, 1.4, 1.2, 12, 160],
        ['Sheep', 'X', 'B', 80, np.nan, 4, np.nan, 1, 365],
    ]), with_mass(cfg, 'sex_mean'))
    assert clean[s.ADULT_MASS].tolist() == [175_000, 80_000]
    assert clean.adult_mass_source.tolist() == ['sex_mean', 'male']


def test_fao_adult_mass_falls_back_to_male(cfg):
    clean, _ = pp.preprocess_fao(fao([['Sheep', 'X', 'A', 80, np.nan, 4, np.nan, 1, 365]]), cfg)
    assert clean[s.ADULT_MASS][0] == 80_000
    assert clean.adult_mass_source[0] == 'male'


def test_fao_filters(cfg):
    clean, log = pp.preprocess_fao(fao([
        ['Cattle', 'Iraq', 'Karradi', 500, 400, 30, 30, 3.6, 400],   # cattle litter > 3
        ['Goat', 'X', 'G', 50, 40, 3, 3, 144, 300],                   # litter > 30
        ['Sheep', 'X', 'S', 60, 50, 4, 4, 12, 10],                    # litter > 10; interval in months?
        ['Sheep', 'X', 'P', 60, 50, 4, 4, 1.5, 150],                  # interval = pregnancy length
        ['Cattle', 'X', 'C', 500, 30, 30, 29, 1, 0],                  # female neonate >= 0.9 adult; interval 0
        ['Cattle', 'X', 'OK', 500, 400, 30, 30, 3.0, 303.8],          # boundaries kept
        ['Pig', 'X', 'Pg', 200, 150, 1.4, 1.2, 12, 140.0],            # pig: <= 115.1 + 25
    ]), with_mass(cfg, 'female'))
    c = clean.set_index(s.ID)
    assert np.isnan(c.loc['Cattle|Iraq|Karradi', s.LITTER_SIZE])
    assert np.isnan(c.loc['Goat|X|G', s.LITTER_SIZE])
    assert np.isnan(c.loc['Sheep|X|S', s.LITTER_SIZE])
    assert np.isnan(c.loc['Sheep|X|S', s.INTERBIRTH_INTERVAL])
    assert np.isnan(c.loc['Sheep|X|P', s.INTERBIRTH_INTERVAL])
    assert np.isnan(c.loc['Pig|X|Pg', s.INTERBIRTH_INTERVAL])
    # Female weights removed -> adult mass falls back to the male weight; the
    # neonate mass is then the male birth weight alone.
    assert c.loc['Cattle|X|C', s.ADULT_MASS] == 500_000
    assert c.loc['Cattle|X|C', 'adult_mass_source'] == 'male'
    assert c.loc['Cattle|X|C', s.NEONATE_MASS] == 30_000
    assert np.isnan(c.loc['Cattle|X|C', s.INTERBIRTH_INTERVAL])
    ok = c.loc['Cattle|X|OK']
    assert ok[s.LITTER_SIZE] == 3.0 and ok[s.INTERBIRTH_INTERVAL] == 303.8

    rules = log.to_frame().groupby('rule').size().to_dict()
    assert rules == {'Cattle litter size > 3': 1, 'Litter size AVG > 30': 1,
                     'Sheep litter size > 10': 1,
                     'Sheep interval <= gestation 149.2 + 21 d': 2,
                     'Pig interval <= gestation 115.1 + 25 d': 1,
                     'nonpositive': 1, 'neonate >= 0.333 x adult (same sex)': 2}


def test_fao_neonate_at_most_a_third_of_adult(cfg):
    clean, log = pp.preprocess_fao(fao([
        ['Sheep', 'X', 'Lamb35', 70, 66, 35, 35, 1.5, 245],     # 35 kg lamb, per-sex check
        ['Sheep', 'X', 'Ok', 70, 60, 19.9, 19.9, 1, 365],       # 0.33 of female: kept
        ['Cattle', 'X', 'Mixed', 900, 250, 120, 80, 1, 365],    # passes per sex (120/900, 80/250 = 0.32)
    ]), with_mass(cfg, 'female'))                                                    # but mean 100 kg vs female 250 kg = 0.4
    c = clean.set_index(s.ID)
    assert np.isnan(c.loc['Sheep|X|Lamb35', s.NEONATE_MASS])
    assert c.loc['Sheep|X|Ok', s.NEONATE_MASS] == pytest.approx(19_900)
    assert np.isnan(c.loc['Cattle|X|Mixed', s.NEONATE_MASS])
    assert np.isnan(c.loc['Cattle|X|Mixed', s.ADULT_MASS])
    assert c.loc['Cattle|X|Mixed', 'adult_mass_source'] is None
    rules = log.to_frame().groupby('rule').size().to_dict()
    assert rules == {'neonate >= 0.333 x adult (same sex)': 4, 'neonate >= 0.333 x adult': 2}


def test_fao_adult_weight_filters(cfg):
    raw = fao([
        ['Pig', 'Korea', 'KAYA-Yorkshire', 115, 105, 1.3, 1.3, 12, 160],  # market weight
        ['Pig', 'Korea', 'Jeju Black', 115, 105, 1.0, 1.0, 8, 160],       # native: kept
        ['Pig', 'X', 'Big Landrace', 300, 240, 1.4, 1.4, 12, 160],         # real sow: kept
        ['Cattle', 'India', 'Typo', 255, 2085, 20, 20, 1, 400],           # female > 2x male
        ['Cattle', 'X', 'Ok', 600, 450, 35, 35, 1, 400],
        ['Cattle', 'Y', 'Ok2', 700, 500, 35, 35, 1, 400],
        ['Cattle', 'Z', 'Heavy', np.nan, 2100, 35, 35, 1, 400],           # > 4x median female
    ])
    raw['Transboundary name'] = ['', '', '', '', '', '', '']
    clean, log = pp.preprocess_fao(raw, with_mass(cfg, 'female'))
    c = clean.set_index(s.ID)
    assert np.isnan(c.loc['Pig|Korea|KAYA-Yorkshire', s.ADULT_MASS])
    assert c.loc['Pig|Korea|Jeju Black', s.ADULT_MASS] == 105_000
    assert c.loc['Pig|X|Big Landrace', s.ADULT_MASS] == 240_000
    assert np.isnan(c.loc['Cattle|India|Typo', s.ADULT_MASS])        # both weights removed
    assert c.loc['Cattle|X|Ok', s.ADULT_MASS] == 450_000
    assert np.isnan(c.loc['Cattle|Z|Heavy', s.ADULT_MASS])
    rules = log.to_frame().groupby('rule').size().to_dict()
    assert rules == {'commercial pig line, sow < 150 kg': 2, 'female > 2 x male weight': 2,
                     'female > 4 x species median weight': 1}


def test_fao_commercial_line_matched_by_transboundary_name(cfg):
    raw = fao([['Pig', 'Korea', 'NHSO', 115, 105, 0.65, 0.65, 16, 160]])
    raw['Transboundary name'] = ['Large White']
    clean, _ = pp.preprocess_fao(raw, with_mass(cfg, 'female'))
    assert np.isnan(clean[s.ADULT_MASS][0])


def test_fao_drops_later_exact_duplicates(cfg):
    clean, log = pp.preprocess_fao(fao([
        ['Goat', 'Brazil', 'Boer', 90, 60, 3.5, 3.5, 1.8, 240],
        ['Goat', 'Brazil', 'Kalahari', 90, 60, 3.5, 3.5, 1.8, 240],   # same values: dropped
        ['Sheep', 'Brazil', 'Boerish', 90, 60, 3.5, 3.5, 1.8, 240],   # other species: kept
        ['Goat', 'X', 'Sparse1', 90, 60, np.nan, np.nan, 1.8, 240],  # incomplete: kept
        ['Goat', 'X', 'Sparse2', 90, 60, np.nan, np.nan, 1.8, 240],
    ]), with_mass(cfg, 'female'))
    assert clean[s.ID].tolist() == ['Goat|Brazil|Boer', 'Sheep|Brazil|Boerish',
                                    'Goat|X|Sparse1', 'Goat|X|Sparse2']
    assert log.to_frame().set_index('rule').loc[
        'duplicate of an earlier record (same species, same values)', s.ID] == 'Goat|Brazil|Kalahari'
