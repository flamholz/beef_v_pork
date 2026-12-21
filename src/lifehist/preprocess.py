"""Read each raw database, rename to the shared columns (schema.py), and filter.

Each preprocess_* function takes a raw DataFrame as read from disk and the
config dict, and returns (clean DataFrame, FilterLog). Units are converted to
g and days here so everything downstream is in the same units.
"""

import numpy as np
import pandas as pd

from . import filters as f
from . import schema as s


def _taxonomy_and_traits(df, id_col, taxonomy_cols, trait_cols):
    out = pd.DataFrame({s.ID: df[id_col].str.strip()})
    for new, old in zip(s.TAXONOMY, taxonomy_cols):
        out[new] = df[old].str.strip()
    for new, old in trait_cols.items():
        out[new] = pd.to_numeric(df[old], errors='coerce')
    out[s.GROUP] = s.WILD
    return out.reset_index(drop=True)


def _common_wild_filters(df, cfg, log):
    df = f.nonpositive_to_nan(df, s.MEASURED, log)
    df = f.neonate_vs_adult(df, s.NEONATE_MASS, s.ADULT_MASS,
                            cfg['filters']['max_neonate_to_adult_ratio'], log)
    df = f.max_value(df, s.LITTER_SIZE, cfg['filters']['max_litter_size'], log)
    # No minimum interbirth interval for wild mammals: voles and some mice
    # really do give birth every ~17-20 days (postpartum estrus).
    return df


# AnAge column -> shared column. All AnAge masses are in g and intervals in days.
# "Adult weight (g)" is the typical adult mass. AnAge's "Body mass (g)" is the
# mass of the animals in which metabolic rate was measured, which is why it is
# only present for species with a metabolic rate; it is not used here.
# Neither is sex-specific.
ANAGE_TRAITS = {
    s.ADULT_MASS: 'Adult weight (g)',
    s.NEONATE_MASS: 'Birth weight (g)',
    s.LITTER_SIZE: 'Litter/Clutch size',
    s.LITTERS_PER_YEAR_REPORTED: 'Litters/Clutches per year',
    s.INTERBIRTH_INTERVAL: 'Inter-litter/Interbirth interval',
}


def read_anage(path):
    return pd.read_csv(path, sep='\t')


def preprocess_anage(raw, cfg):
    log = f.FilterLog('anage')
    df = raw.copy()
    df['_binomial'] = df.Genus.str.strip() + ' ' + df.Species.str.strip()
    df = df.rename(columns={'_binomial': s.ID})

    # Row filter: mammals only.
    #
    # AnAge's "Data quality" column is deliberately NOT used as a filter. It is
    # "a qualifier of the confidence placed in the longevity data", based on
    # the source of the maximum-longevity record, sample size and captive
    # breeding; 'low' means only "without an established maximum longevity"
    # (https://genomics.senescence.info/help.html). It says nothing about the
    # body mass and reproductive traits used here. Filtering on it (as an
    # earlier version did, keeping acceptable/high) dropped ~130 mammals with
    # complete fecundity data for no relevant reason.
    df = f.drop_rows(df, df.Class != 'Mammalia', 'not a mammal', log)

    out = _taxonomy_and_traits(df, s.ID, ['Order', 'Family', 'Genus', 'Species'],
                               ANAGE_TRAITS)
    return _common_wild_filters(out, cfg, log), log


# PanTHERIA column -> shared column. Masses in g, intervals in days. Missing = -999.
PANTHERIA_TRAITS = {
    s.ADULT_MASS: '5-1_AdultBodyMass_g',
    s.NEONATE_MASS: '5-3_NeonateBodyMass_g',
    s.LITTER_SIZE: '15-1_LitterSize',
    s.LITTERS_PER_YEAR_REPORTED: '16-1_LittersPerYear',
    s.INTERBIRTH_INTERVAL: '14-1_InterbirthInterval_d',
}


def read_pantheria(path):
    return pd.read_csv(path, sep='\t', na_values=[-999, '-999'])


def preprocess_pantheria(raw, cfg):
    log = f.FilterLog('pantheria')
    out = _taxonomy_and_traits(
        raw, 'MSW05_Binomial',
        ['MSW05_Order', 'MSW05_Family', 'MSW05_Genus', 'MSW05_Species'],
        PANTHERIA_TRAITS)
    return _common_wild_filters(out, cfg, log), log


# Ernest 2003 column -> shared column. Masses in g; missing = -999. Adult mass
# is "Average mass of a non-pregnant adult female" (only female-specific
# sources for strongly dimorphic species). Ernest gives litters/yr but no
# interbirth interval, so litters/yr is used only where reported. Gestation,
# weaning and lifespan (months) are not used.
ERNEST_TRAITS = {
    s.ADULT_MASS: 'mass(g)',
    s.NEONATE_MASS: 'newborn(g)',
    s.LITTER_SIZE: 'litter size',
    s.LITTERS_PER_YEAR_REPORTED: 'litters/year',
}


def read_ernest(path):
    return pd.read_csv(path, sep='\t', encoding='latin1', na_values=[-999, '-999'])


def preprocess_ernest(raw, cfg):
    """Ernest 2003 (placental nonvolant mammals), one row per species."""
    log = f.FilterLog('ernest')
    # The file ends with blank tab-only lines.
    df = raw.dropna(subset=['Genus', 'species']).copy()
    df['_binomial'] = df.Genus.str.strip() + ' ' + df.species.str.strip()
    out = _taxonomy_and_traits(df, '_binomial', ['order', 'family', 'Genus', 'species'],
                               ERNEST_TRAITS)
    out[s.INTERBIRTH_INTERVAL] = np.nan
    return _common_wild_filters(out, cfg, log), log


def read_fao(path):
    return pd.read_csv(path)


ADULT_MASS_MODES = ('female', 'sex_mean')


def livestock_adult_mass(male, female, mode='female'):
    """Adult mass (same units as the inputs) and its source, per ADULT_MASS_MODES."""
    if mode not in ADULT_MASS_MODES:
        raise ValueError(f'fao.adult_mass must be one of {ADULT_MASS_MODES}, not {mode!r}')
    male, female = pd.Series(male, dtype=float), pd.Series(female, dtype=float)
    has_m, has_f = male.notna().to_numpy(), female.notna().to_numpy()
    if mode == 'female':
        mass = female.fillna(male)
        source = np.select([has_f, has_m], ['female', 'male'], None)
    else:
        mass = pd.concat([male, female], axis=1).mean(axis=1)
        source = np.select([has_m & has_f, has_f, has_m], ['sex_mean', 'female', 'male'], None)
    return mass, source


def preprocess_fao(raw, cfg):
    """FAO DAD-IS breeds. Weights are in kg; parturition interval in days.

    adult_mass_g depends on cfg['fao']['adult_mass'] (default 'female'):
      female    the female adult weight where reported, otherwise the male
                weight; adult_mass_source is 'female' or 'male'.
      sex_mean  the mean of the male and female weights where both are
                reported, otherwise whichever exists ('sex_mean', 'female' or
                'male'). This matches the AnAge/PanTHERIA masses, which do
                not distinguish the sexes; female matches Ernest 2003.
    neonate_mass_g is the mean of the male and female birth weights, since
    young of both sexes are born.

    Filters (thresholds and sources in config.yaml filters): neonate vs.
    adult mass per sex, litter size caps, minimum parturition interval
    (gestation + min_rebreed_d), commercial pig lines at market weight,
    female weight > max_female_to_male_mass x male, female weight far above
    the species median, and exact duplicate records (later ones dropped).
    """
    log = f.FilterLog('fao')
    fcfg = cfg['filters']
    df = raw[raw.Specie.isin(cfg['fao']['species'])].copy()
    df[s.ID] = (df.Specie.str.strip() + '|' + df.Country.str.strip() + '|'
                + df['Breed/Most common name'].str.strip())

    weight_cols = ['Weight males', 'Weight females',
                   'Birth weight males', 'Birth weight females']
    other_cols = ['Litter size AVG', 'Parturition interval (day) AVG']
    for c in weight_cols + other_cols:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df = f.nonpositive_to_nan(df, weight_cols + other_cols, log)

    # Birth weight vs. adult weight, per sex.
    max_ratio = fcfg['max_neonate_to_adult_ratio_livestock']
    for sex in ['males', 'females']:
        df = f.neonate_vs_adult(df, f'Birth weight {sex}', f'Weight {sex}', max_ratio, log,
                                rule=f'neonate >= {max_ratio:.3g} x adult (same sex)')

    df = f.max_value(df, 'Litter size AVG', fcfg['max_litter_size'], log)
    for species, max_ls in fcfg['max_litter_size_by_species'].items():
        df = f.max_value(df, 'Litter size AVG', max_ls, log,
                         where=df.Specie == species,
                         rule=f'{species} litter size > {max_ls}')
    for species, gestation in cfg['fao_gestation_d'].items():
        rebreed = fcfg['min_rebreed_d'][species]
        df = f.at_or_below(df, 'Parturition interval (day) AVG', gestation + rebreed, log,
                           where=df.Specie == species,
                           rule=f'{species} interval <= gestation {gestation} + {rebreed} d')
    df = _fao_adult_weight_filters(df, fcfg, log)

    adult_mass, adult_source = livestock_adult_mass(
        df['Weight males'], df['Weight females'], cfg['fao'].get('adult_mass', 'female'))
    out = pd.DataFrame({
        s.ID: df[s.ID],
        s.GROUP: df.Specie.str.strip(),
        'country': df.Country.str.strip(),
        'breed': df['Breed/Most common name'].str.strip(),
        s.ADULT_MASS: adult_mass * 1000,
        'adult_mass_source': adult_source,
        s.NEONATE_MASS: df[['Birth weight males', 'Birth weight females']].mean(axis=1) * 1000,
        s.LITTER_SIZE: df['Litter size AVG'],
        s.LITTERS_PER_YEAR_REPORTED: np.nan,  # FAO reports only the interval
        s.INTERBIRTH_INTERVAL: df['Parturition interval (day) AVG'],
    })
    # Again on the final values (female adult vs. mean neonate), which can
    # combine values that passed the per-sex check.
    out = f.neonate_vs_adult(out, s.NEONATE_MASS, s.ADULT_MASS, max_ratio, log,
                             rule=f'neonate >= {max_ratio:.3g} x adult')
    # Tighter per-species caps on neonate / female adult mass. Only the
    # neonate value is removed: the adult weights involved are typical.
    for species, r in fcfg.get('max_neonate_to_adult_ratio_by_species', {}).items():
        out = f.neonate_vs_adult(out, s.NEONATE_MASS, s.ADULT_MASS, r, log,
                                 where=out[s.GROUP] == species, neonate_only=True,
                                 rule=f'{species} neonate >= {r:.3g} x adult')
    out.loc[out[s.ADULT_MASS].isna(), 'adult_mass_source'] = None
    if fcfg.get('drop_duplicate_records', False):
        out = drop_duplicate_records(out, log)
    return out.reset_index(drop=True), log


ADULT_WEIGHTS = ['Weight males', 'Weight females']


def _fao_adult_weight_filters(df, fcfg, log):
    """Remove implausible adult weights (kg) in the raw FAO columns."""
    male, female = df['Weight males'], df['Weight females']

    # Commercial pig lines listed at market weight: both weights removed.
    lines = fcfg['commercial_pig_lines']
    pattern = '|'.join(lines['names'])
    names = df['Breed/Most common name'].fillna('')
    if 'Transboundary name' in df:
        names = names + ' ' + df['Transboundary name'].fillna('')
    commercial = (df.Specie == 'Pig') & names.str.contains(pattern, case=False)
    df = f.set_nan(df, commercial & (female < lines['min_sow_kg']), ADULT_WEIGHTS,
                   f'commercial pig line, sow < {lines["min_sow_kg"]} kg', log)

    # Female much heavier than male: can't tell which is wrong, remove both.
    k = fcfg['max_female_to_male_mass']
    male, female = df['Weight males'], df['Weight females']
    df = f.set_nan(df, female > k * male, ADULT_WEIGHTS, f'female > {k:g} x male weight', log)

    # Female far above the species median (median over all of the species' records).
    k = fcfg['max_female_mass_to_species_median']
    female = df['Weight females']
    median = female.groupby(df.Specie).transform('median')
    return f.set_nan(df, female > k * median, ['Weight females'],
                     f'female > {k:g} x species median weight', log)


DUPLICATE_KEY = [s.GROUP, s.ADULT_MASS, s.NEONATE_MASS, s.LITTER_SIZE, s.INTERBIRTH_INTERVAL]


def drop_duplicate_records(out, log):
    """Drop records whose values for every input used (DUPLICATE_KEY, all
    present) repeat an earlier record of the same species; the first is kept."""
    complete = out[DUPLICATE_KEY].notna().all(axis=1)
    dup = (out.loc[complete, DUPLICATE_KEY].duplicated(keep='first')
           .reindex(out.index, fill_value=False).astype(bool))
    return f.drop_rows(out, dup, 'duplicate of an earlier record (same species, same values)', log)
