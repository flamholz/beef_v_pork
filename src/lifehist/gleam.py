"""FAO GLEAM 2.0 regional herd parameters, as a reference for the livestock data.

GLEAM (Global Livestock Environmental Assessment Model) publishes default herd
parameters per region and production system in Supplement S1. They are
compiled from literature, surveys and expert knowledge, so they are an
independent check on the per-breed FAO DAD-IS values. They are drawn on the
calculation figure, not fitted.

Young mass rate = offspring birth weight x litter size x parturitions per year:
  cattle  calf weight (Ckg) x 1 x fertility rate (FR, % of adult cows calving
          per year) / 100
  pigs    piglet weight (Ckg) x litter size x FR (parturitions per sow per
          year). GLEAM's tables give no litter size, so pigs get a low-high
          range from config gleam.pig_litter_size.
"""
import numpy as np
import pandas as pd

from . import schema as s
from .preprocess import livestock_adult_mass

# Supplement S1 sheet -> (species, system). Species names match fao.species.
SHEETS = {'Tab. 2.4': ('Cattle', 'dairy'),
          'Tab. 2.5': ('Cattle', 'beef'),
          'Tab. 2.14': ('Pig', 'backyard'),
          'Tab. 2.15': ('Pig', 'intermediate'),
          'Tab. 2.16': ('Pig', 'industrial')}

# Region codes as in the sheets' footnote. Full names, so 'NA' isn't read as missing.
REGIONS = {'NA': 'North America', 'RUS': 'Russian Federation', 'WE': 'Western Europe',
           'EE': 'Eastern Europe', 'NENA': 'Near East and North Africa',
           'ESEA': 'East and Southeast Asia', 'OCE': 'Oceania', 'SA': 'South Asia',
           'LAC': 'Latin America and the Caribbean', 'SSA': 'Sub-Saharan Africa'}

# Row codes (in parentheses in the parameter names) -> output columns.
CODES = {'AFkg': 'adult_female_kg', 'AMkg': 'adult_male_kg',
         'Ckg': 'offspring_kg', 'FR': 'fertility'}


def _code(label):
    """'Adult females (AFkg)' -> 'AFkg'; 'Fertility (FR) (parturition/sow/year)' -> 'FR'."""
    if not isinstance(label, str) or '(' not in label:
        return None
    return label.split('(', 1)[1].split(')', 1)[0].strip()


def parse_sheet(rows):
    """rows: the sheet's cell values, row by row. Returns one row per region
    with the CODES columns; regions GLEAM leaves blank ('-') are dropped."""
    rows = [list(r) for r in rows]
    # The table may be offset (S1 starts in column B): align on the header cell.
    at = next(((i, r.index('Parameter')) for i, r in enumerate(rows) if 'Parameter' in r), None)
    if at is None:
        raise ValueError('no "Parameter" header row')
    rows = [r[at[1]:] for r in rows]
    header = rows[at[0]]
    regions = [c for c in header[1:] if c is not None]
    unknown = set(regions) - set(REGIONS)
    if unknown:
        raise ValueError(f'unknown GLEAM regions {sorted(unknown)}')
    found = {}
    for r in rows:
        code = _code(r[0]) if r else None
        if code in CODES and CODES[code] not in found:
            found[CODES[code]] = pd.to_numeric(pd.Series(r[1:1 + len(regions)]),
                                               errors='coerce').to_numpy()
    missing = set(CODES.values()) - set(found)
    if missing:
        raise ValueError(f'GLEAM sheet lacks {sorted(missing)}')
    out = pd.DataFrame(found).assign(region=[REGIONS[c] for c in regions])
    return out.dropna(subset=list(CODES.values())).reset_index(drop=True)


def read_gleam(path):
    """The cattle and pig herd-parameter tables from Supplement S1."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    parts = [parse_sheet(wb[sheet].iter_rows(values_only=True)).assign(
                 species=species, system=system)
             for sheet, (species, system) in SHEETS.items()]
    return pd.concat(parts, ignore_index=True)


def young_mass_rates(params, adult_mass_mode, pig_litter_size):
    """Adult mass (g; same definition as the livestock data) and young mass
    rate (g/yr) per region and system. Cattle have one calf per calving, so
    their low and high rates are equal; pigs span pig_litter_size (lo, hi)."""
    d = params.copy()
    mass, _ = livestock_adult_mass(d.adult_male_kg, d.adult_female_kg, adult_mass_mode)
    d[s.ADULT_MASS] = np.asarray(mass) * 1000
    cattle = d.species == 'Cattle'
    d['parturitions_per_yr'] = np.where(cattle, d.fertility / 100, d.fertility)
    lo, hi = pig_litter_size
    if not 0 < lo <= hi:
        raise ValueError(f'pig_litter_size must be 0 < lo <= hi, got {pig_litter_size}')
    d['litter_size_lo'] = np.where(cattle, 1.0, lo)
    d['litter_size_hi'] = np.where(cattle, 1.0, hi)
    per_yr = d.offspring_kg * 1000 * d.parturitions_per_yr
    d['young_mass_rate_lo_g_per_yr'] = per_yr * d.litter_size_lo
    d['young_mass_rate_hi_g_per_yr'] = per_yr * d.litter_size_hi
    cols = ['species', 'system', 'region', 'adult_female_kg', 'adult_male_kg',
            s.ADULT_MASS, 'offspring_kg', 'fertility', 'parturitions_per_yr',
            'litter_size_lo', 'litter_size_hi',
            'young_mass_rate_lo_g_per_yr', 'young_mass_rate_hi_g_per_yr']
    return d[cols]
