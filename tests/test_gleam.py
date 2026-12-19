"""Reading GLEAM 2.0 Supplement S1 herd tables and their young mass rates."""
import numpy as np
import pandas as pd
import pytest

from lifehist import gleam
from lifehist import schema as s

FOOTNOTE = 'Regions: NA (North America), WE (Western Europe), SSA (Sub-Saharan Africa)'


def cattle_rows():
    return [('TABLE 2.4. Herd parameters for dairy cattle, regional averages',),
            ('Parameter', 'NA', 'WE', 'SSA'),
            ('Live weights (kg)',),
            ('Adult females (AFkg)', 750, 594, '-'),
            ('Adult males (AMkg)', 894, 773, '-'),
            ('Calves (Ckg)', 41, 40, '-'),
            ('Meat female animals (MFkg)', 561, 541, '-'),
            ('Rates (percentage)',),
            ('Fertility rate (FR)', 80, 82.7, '-'),
            ('Age at first calving (AFC) (years)', 2.1, 2.3, '-'),
            (FOOTNOTE,)]


def test_parse_sheet_reads_codes_and_drops_blank_regions():
    d = gleam.parse_sheet(cattle_rows())
    assert d.region.tolist() == ['North America', 'Western Europe']
    assert d.adult_female_kg.tolist() == [750, 594]
    assert d.offspring_kg.tolist() == [41, 40]
    assert d.fertility.tolist() == [80, 82.7]


def test_parse_sheet_offset_table():
    # Supplement S1 tables start in column B.
    d = gleam.parse_sheet([(None,) + r for r in cattle_rows()])
    assert d.adult_female_kg.tolist() == [750, 594]


def test_parse_sheet_pig_fertility_label():
    rows = [('Parameter', 'NA'), ('Adult females (AFkg)', 220), ('Adult males (AMkg)', 250),
            ('Piglets (Ckg)', 1.2), ('Fertility (FR) (parturition/sow/year)', 2.4)]
    d = gleam.parse_sheet(rows)
    assert d.fertility.tolist() == [2.4] and d.offspring_kg.tolist() == [1.2]


def test_parse_sheet_rejects_missing_rows_and_unknown_regions():
    with pytest.raises(ValueError, match='lacks'):
        gleam.parse_sheet([('Parameter', 'NA'), ('Adult females (AFkg)', 1)])
    with pytest.raises(ValueError, match='unknown GLEAM regions'):
        gleam.parse_sheet([('Parameter', 'MARS')])


def params():
    return pd.DataFrame({'species': ['Cattle', 'Pig'], 'system': ['dairy', 'industrial'],
                         'region': ['North America'] * 2,
                         'adult_female_kg': [600.0, 220.0], 'adult_male_kg': [800.0, 250.0],
                         'offspring_kg': [40.0, 1.2], 'fertility': [80.0, 2.4]})


def test_young_mass_rates_cattle_and_pig_range():
    d = gleam.young_mass_rates(params(), 'sex_mean', (6, 14)).set_index('species')
    assert d.loc['Cattle', s.ADULT_MASS] == 700_000
    assert d.loc['Cattle', 'young_mass_rate_lo_g_per_yr'] == pytest.approx(40_000 * 0.8)
    assert d.loc['Cattle', 'young_mass_rate_hi_g_per_yr'] == pytest.approx(40_000 * 0.8)
    assert d.loc['Pig', 'young_mass_rate_lo_g_per_yr'] == pytest.approx(1200 * 2.4 * 6)
    assert d.loc['Pig', 'young_mass_rate_hi_g_per_yr'] == pytest.approx(1200 * 2.4 * 14)


def test_young_mass_rates_female_mode_and_bad_range():
    d = gleam.young_mass_rates(params(), 'female', (6, 14))
    assert d[s.ADULT_MASS].tolist() == [600_000, 220_000]
    with pytest.raises(ValueError, match='pig_litter_size'):
        gleam.young_mass_rates(params(), 'female', (14, 6))


def test_read_gleam_from_workbook(tmp_path):
    openpyxl = pytest.importorskip('openpyxl')
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for sheet, (species, _) in gleam.SHEETS.items():
        ws = wb.create_sheet(sheet)
        rows = cattle_rows() if species == 'Cattle' else [
            ('Parameter', 'NA', 'WE'), ('Adult females (AFkg)', '-', 225),
            ('Adult males (AMkg)', '-', 265), ('Piglets (Ckg)', '-', 1.2),
            ('Fertility (FR) (parturition/sow/year)', '-', 2.3)]
        for r in rows:
            ws.append(list(r))
    path = tmp_path / 's1.xlsx'
    wb.save(path)
    d = gleam.read_gleam(path)
    assert sorted(d.groupby(['species', 'system']).size().to_dict().items()) == [
        (('Cattle', 'beef'), 2), (('Cattle', 'dairy'), 2), (('Pig', 'backyard'), 1),
        (('Pig', 'industrial'), 1), (('Pig', 'intermediate'), 1)]
