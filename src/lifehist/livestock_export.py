"""Export the filtered livestock breeds, ranked against the wild-mammal trend.

Each breed with a young mass rate gets its taxonomy (from config
fao_taxonomy) and its ratio to the wild-mammal young mass rate trend at its
own adult mass: ratio > 1 means more young mass per year than a wild mammal
of that mass is expected to produce. Rows are grouped taxonomically (order,
then family, then species); within each level, groups are ordered by their
median ratio, and breeds by their own ratio, highest first.
Sorting uses full precision; for export, round_sig rounds only the derived
columns (derived_cols), never the measured ones.
"""
import numpy as np
import pandas as pd

from . import schema as s

RANK_TREND = 'phylo. RMA'  # the trend used for sorting (the talk-figure trend)

TAXON_COLS = ['order', 'family', 'genus', 'binomial']
TRAIT_COLS = [s.ADULT_MASS, 'adult_mass_source', s.NEONATE_MASS, s.LITTER_SIZE,
              s.LITTERS_PER_YEAR_REPORTED, s.INTERBIRTH_INTERVAL, s.LITTERS_PER_YEAR,
              s.LITTERS_PER_YEAR_SOURCE, s.YOUNG_PER_YEAR, s.YOUNG_MASS_RATE]


def ratio_col(label):
    return 'ratio_vs_' + label.replace('. ', '_').replace(' ', '_')


def rank_breeds(livestock, taxonomy, trends, rank_trend=RANK_TREND):
    """livestock: derived livestock table; taxonomy: config fao_taxonomy;
    trends: [(label, prefactor, exponent)] as from sensitivity.wild_trends."""
    if rank_trend not in [t[0] for t in trends]:
        raise ValueError(f'no {rank_trend!r} trend to rank by')
    d = livestock[(livestock[s.ADULT_MASS] > 0) & (livestock[s.YOUNG_MASS_RATE] > 0)].copy()
    missing = set(d[s.GROUP]) - set(taxonomy)
    if missing:
        raise ValueError(f'no fao_taxonomy entry for {sorted(missing)}')
    tax = pd.DataFrame.from_dict(taxonomy, orient='index')[TAXON_COLS]
    d = d.join(tax, on=s.GROUP)
    for label, a, b in trends:
        d[ratio_col(label)] = d[s.YOUNG_MASS_RATE] / (a * d[s.ADULT_MASS] ** b)
    key = ratio_col(rank_trend)
    d['log10_' + key] = np.log10(d[key])

    # Order each taxonomic level by its median ratio (highest first), then breeds.
    sort_cols, ascending = [], []
    for level in ['order', 'family', s.GROUP]:
        med = d.groupby(level)[key].median()
        d[f'_{level}_rank'] = -d[level].map(med)
        sort_cols += [f'_{level}_rank', level]
        ascending += [True, True]
    d = d.sort_values(sort_cols + [key, s.ID], ascending=ascending + [False, True])
    d = d.drop(columns=[c for c in d if c.startswith('_')])

    ratios = [ratio_col(t[0]) for t in trends]
    cols = (TAXON_COLS + [s.GROUP, 'country', 'breed', s.ID] + ratios
            + ['log10_' + key] + TRAIT_COLS)
    return d[[c for c in cols if c in d]].reset_index(drop=True)


def derived_cols(df):
    """Columns computed by the pipeline (ratios and schema.DERIVED), as opposed
    to the measured values (schema.MEASURED), which are left as reported."""
    return [c for c in df if c.startswith(('ratio_vs_', 'log10_ratio_vs_'))
            or c in s.DERIVED]


def round_sig(df, cols, digits=2):
    """Round the given float columns to `digits` significant figures (NaN kept)."""
    out = df.copy()
    for c in cols:
        x = out[c].to_numpy()
        with np.errstate(divide='ignore', invalid='ignore'):
            mag = np.floor(np.log10(np.abs(x)))
        scale = 10.0 ** (digits - 1 - np.where(np.isfinite(mag), mag, 0))
        out[c] = np.round(x * scale) / scale
    return out
