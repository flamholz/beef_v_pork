"""Sensitivity of the livestock comparison to how livestock adult mass is defined.

The wild-mammal masses are female (Ernest 2003, wild.source: ernest) or don't
distinguish the sexes (AnAge/PanTHERIA). This module reprocesses the FAO data with each
fao.adult_mass mode and compares where the livestock fall relative to the
wild-mammal trends. The wild-only trends do not involve livestock, so they
are read from the main fits unchanged.
"""
import copy

import numpy as np
import pandas as pd

from . import schema as s
from .derive import add_derived
from .fit import fit_power_law
from .preprocess import ADULT_MASS_MODES, preprocess_fao

MODE_LABELS = {'female': 'female mass', 'sex_mean': 'mean of male and female'}


def wild_trends(fits, all_fits, tree='upham2019'):
    """The two wild-only young mass rate trends: (label, prefactor, exponent)."""
    t = s.YOUNG_MASS_RATE
    odr = fits[(fits.trait == t) & (fits.subset == 'wild')].iloc[0]
    prma = all_fits[(all_fits.trait == t) & (all_fits.subset == 'wild')
                    & (all_fits.tree == tree) & (all_fits.method == 'phylo. RMA')].iloc[0]
    return [('ODR', odr.prefactor, odr.exponent),
            ('phylo. RMA', prma.prefactor, prma.exponent)]


def livestock_for_mode(raw_fao, cfg, mode):
    c = copy.deepcopy(cfg)
    c['fao']['adult_mass'] = mode
    clean, _ = preprocess_fao(raw_fao, c)
    return add_derived(clean, c['days_per_year'])


def species_ratios(livestock, trends):
    """Per species: median adult mass and young mass rate, and the ratio of the
    median young mass rate to each trend's prediction at the median mass."""
    d = livestock[(livestock[s.ADULT_MASS] > 0) & (livestock[s.YOUNG_MASS_RATE] > 0)]
    med = d.groupby(s.GROUP).agg(n=(s.ADULT_MASS, 'size'),
                                 adult_mass_g=(s.ADULT_MASS, 'median'),
                                 young_mass_rate_g_per_yr=(s.YOUNG_MASS_RATE, 'median'))
    for label, a, b in trends:
        med[f'ratio_{label}'] = med.young_mass_rate_g_per_yr / (a * med.adult_mass_g ** b)
    return med.reset_index()


def compare(raw_fao, cfg, mammals, fits, all_fits, modes=ADULT_MASS_MODES):
    """Returns (ratios, odr_fits): long tables with a 'mode' column."""
    trends = wild_trends(fits, all_fits)
    ratio_rows, fit_rows = [], []
    for mode in modes:
        lv = livestock_for_mode(raw_fao, cfg, mode)
        ratio_rows.append(species_ratios(lv, trends).assign(mode=mode))
        both = pd.concat([mammals, lv], ignore_index=True)
        for subset, d in [('livestock', lv), ('combined', both)]:
            f = fit_power_law(d[s.ADULT_MASS], d[s.YOUNG_MASS_RATE])
            fit_rows.append(dict(mode=mode, subset=subset, **f))
    return pd.concat(ratio_rows, ignore_index=True), pd.DataFrame(fit_rows)


WILD_MASS_BASIS = {
    'ernest': 'Wild-mammal masses (Ernest 2003) are female, so "female mass" puts both '
              'groups on the same basis.',
    'anage_pantheria': 'Wild-mammal masses (AnAge/PanTHERIA) do not distinguish the sexes, '
                       'so "mean of male and female" puts both groups on the same basis.',
}


def markdown(ratios, odr_fits, trends, wild_source='ernest'):
    lines = ['Livestock young mass rate relative to wild-mammal trends, with livestock '
             'adult mass defined two ways (config: fao.adult_mass). '
             + WILD_MASS_BASIS[wild_source] + ' Ratio = median breed young mass rate / '
             'trend prediction at the median breed mass.',
             '',
             'Trends (wild species only): ' + '; '.join(
                 f'{label}: exponent {b:.3f}' for label, _, b in trends),
             '',
             '| Species | Livestock mass | N | Median adult mass | Ratio vs. ODR | '
             'Ratio vs. phylo. RMA |',
             '|---|---|---:|---:|---:|---:|']
    for _, r in ratios.sort_values([s.GROUP if s.GROUP in ratios else 'group', 'mode']).iterrows():
        lines.append(f'| {r[s.GROUP]} | {MODE_LABELS[r["mode"]]} | {r.n} | '
                     f'{r.adult_mass_g / 1000:.0f} kg | {r["ratio_ODR"]:.2f} | '
                     f'{r["ratio_phylo. RMA"]:.2f} |')
    lines += ['', 'ODR fits of young mass rate vs. adult mass (no bootstrap):', '',
              '| Data | Livestock mass | N | Exponent | R |', '|---|---|---:|---:|---:|']
    for _, r in odr_fits.sort_values(['subset', 'mode']).iterrows():
        lines.append(f'| {r.subset} | {MODE_LABELS[r["mode"]]} | {r.n} | '
                     f'{r.exponent:.3f} | {r.r:.2f} |')
    return '\n'.join(lines) + '\n'
