"""Vetted commercial livestock records from developed-country recorded data.

data/vetted_livestock.csv holds one source value per row (record_id, trait,
value, unit, source_id, ...), in the units the source reports, with
data/vetted_livestock_sources.csv giving the citations. This module converts
each record to the pipeline's units and computes its young mass rate. The
records are drawn on the calculation figure for comparison; they are not
fitted.

Traits:
  female_mass                    mature cow or sow weight
  birth_mass                     mean birth weight of a calf or piglet
  birth_mass_heifer_adjustment   (optional) for birth weights reported on a
                                 steer (male) basis: how much lighter heifers
                                 are; the sex mean is birth_mass - adj / 2
  calves_born_per_cow_per_yr     cattle: calf crop born (%), i.e. young per
                                 cow per year
  litters_per_sow_per_yr,
  born_alive_per_litter          pigs: young per year is their product
  young_produced_per_doe_per_yr,
  young_produced_per_litter      rabbits (French RENACEB "produits"): their
                                 ratio is litters per doe per year, which
                                 times born_alive_per_litter is young per year

Adult mass is the female weight only: none of the sources gives male weights.
"""
import numpy as np
import pandas as pd

from . import schema as s

LB_G = 453.59237
MASS_G = {'kg': 1000.0, 'g': 1.0, 'lb': LB_G, 'lb (steer basis)': LB_G}
PERCENT = {'% of cows exposed', '% of cows alive at calving'}
COUNT = {'litters/sow/yr', 'piglets/litter', 'kits/litter', 'rabbits/doe/yr',
         'rabbits/litter'}
MASS_TRAITS = {'female_mass', 'birth_mass', 'birth_mass_heifer_adjustment'}
RATE_TRAITS = {'calves_born_per_cow_per_yr', 'litters_per_sow_per_yr',
               'born_alive_per_litter', 'young_produced_per_doe_per_yr',
               'young_produced_per_litter'}
REQUIRED = {'Cattle': {'female_mass', 'birth_mass', 'calves_born_per_cow_per_yr'},
            'Pig': {'female_mass', 'birth_mass', 'litters_per_sow_per_yr',
                    'born_alive_per_litter'},
            'Rabbit': {'female_mass', 'birth_mass', 'born_alive_per_litter',
                       'young_produced_per_doe_per_yr', 'young_produced_per_litter'}}
LABELS = ['record_id', 'species', 'breed_group', 'cross_type', 'population', 'country']


def _convert(row):
    if row.trait in MASS_TRAITS:
        if row.unit not in MASS_G:
            raise ValueError(f'{row.record_id}: unknown mass unit {row.unit!r}')
        return row.value * MASS_G[row.unit]
    if row.trait in RATE_TRAITS:
        if row.unit in PERCENT:
            return row.value / 100
        if row.unit in COUNT:
            return row.value
        raise ValueError(f'{row.record_id}: unknown unit {row.unit!r} for {row.trait}')
    raise ValueError(f'{row.record_id}: unknown trait {row.trait!r}')


def young_mass_rates(records):
    """One row per record_id: adult (female) mass (g), neonate mass (g, mean of
    the sexes), young per year and young mass rate (g/yr)."""
    d = records.copy()
    d['value'] = pd.to_numeric(d['value'])
    dup = d.duplicated(['record_id', 'trait'])
    if dup.any():
        raise ValueError(f'repeated traits: {d.loc[dup, ["record_id", "trait"]].values.tolist()}')
    d['converted'] = d.apply(_convert, axis=1)
    labels = d.groupby('record_id')[LABELS[1:]].first()
    wide = d.pivot(index='record_id', columns='trait', values='converted')
    for rid, species in labels.species.items():
        if species not in REQUIRED:
            raise ValueError(f'{rid}: unsupported species {species!r}')
        missing = {t for t in REQUIRED[species]
                   if t not in wide.columns or pd.isna(wide.at[rid, t])}
        if missing:
            raise ValueError(f'{rid}: missing {sorted(missing)}')
    get = lambda t: wide[t] if t in wide.columns else pd.Series(np.nan, index=wide.index)
    out = labels.copy()
    out[s.ADULT_MASS] = get('female_mass')
    out[s.NEONATE_MASS] = get('birth_mass') - get('birth_mass_heifer_adjustment').fillna(0) / 2
    cattle = out.species == 'Cattle'
    litters = get('litters_per_sow_per_yr').fillna(
        get('young_produced_per_doe_per_yr') / get('young_produced_per_litter'))
    out[s.LITTER_SIZE] = np.where(cattle, np.nan, get('born_alive_per_litter'))
    out[s.LITTERS_PER_YEAR] = np.where(cattle, np.nan, litters)
    out[s.YOUNG_PER_YEAR] = np.where(cattle, get('calves_born_per_cow_per_yr'),
                                     get('born_alive_per_litter') * litters)
    out[s.YOUNG_MASS_RATE] = out[s.NEONATE_MASS] * out[s.YOUNG_PER_YEAR]
    out['sources'] = d.groupby('record_id').source_id.agg(lambda x: ';'.join(dict.fromkeys(x)))
    order = {rid: i for i, rid in enumerate(dict.fromkeys(records.record_id))}
    return (out.reset_index().sort_values('record_id', key=lambda c: c.map(order))
               .reset_index(drop=True))
