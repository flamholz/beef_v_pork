"""Assemble the wild-mammal table: merge AnAge and PanTHERIA, or use one database (Ernest 2003)."""

import numpy as np
import pandas as pd

from . import filters as f
from . import schema as s

# Orders that are not placental, i.e. marsupials and monotremes.
METATHERIAN_ORDERS = [
    'Monotremata', 'Didelphimorphia', 'Paucituberculata', 'Microbiotheria',
    'Dasyuromorphia', 'Peramelemorphia', 'Notoryctemorphia', 'Diprotodontia',
]


def geomean_of_available(*series):
    """Element-wise geometric mean of the non-NaN, positive values across series.

    NaN where no series has a usable value; a lone value is passed through
    unchanged (no exp/log round-off).
    """
    vals = pd.concat([x.where(x > 0) for x in series], axis=1)
    gmean = np.exp(np.log(vals).mean(axis=1, skipna=True))
    single = vals.notna().sum(axis=1) == 1
    return gmean.where(~single, vals.max(axis=1))


def standardize_names(df, upham_taxonomy):
    """Rename species to the Upham et al. 2019 species names where possible.

    AnAge uses current names and PanTHERIA the 2005 (MSW3) names, so the same
    species can appear under two names (e.g. Sapajus apella / Cebus apella).
    A name is kept if it is an Upham species name, else mapped through the
    taxonomy file's MSW3_sciName_matched column, else left as is. The genus
    and species columns are set from the new name; the original name goes in
    `source_name`.
    """
    current = set(upham_taxonomy.Species_Name)
    has_msw3 = upham_taxonomy.MSW3_sciName_matched.notna()
    from_msw3 = dict(zip(upham_taxonomy.MSW3_sciName_matched[has_msw3],
                         upham_taxonomy.Species_Name[has_msw3]))
    df = df.copy()
    df['source_name'] = df[s.ID]
    underscored = df[s.ID].str.replace(' ', '_')
    new = [n if n in current else from_msw3.get(n, n) for n in underscored]
    df[s.ID] = pd.Series(new, index=df.index).str.replace('_', ' ')
    df['genus'] = df[s.ID].str.split().str[0]
    df['species'] = df[s.ID].str.split().str[1]
    return df


def merge_mammals(anage, pantheria, upham_taxonomy=None):
    """Outer join on binomial name (exact match, after standardizing names).

    With upham_taxonomy, names in both databases are first standardized to
    the Upham et al. 2019 names (see standardize_names); the original names are
    kept in anage_name and pantheria_name.
    Numeric traits: geometric mean of the two databases where both have a
    value, otherwise whichever value exists. Taxonomy: AnAge where available
    (more recent), otherwise PanTHERIA. `source` records which databases had
    the species.
    """
    if upham_taxonomy is not None:
        anage = standardize_names(anage, upham_taxonomy)
        pantheria = standardize_names(pantheria, upham_taxonomy)
    a = anage.set_index(s.ID)
    p = pantheria.set_index(s.ID)
    for name, d in [('anage', a), ('pantheria', p)]:
        dups = d.index[d.index.duplicated()].unique().tolist()
        if dups:
            raise ValueError(f'duplicate binomial names in {name}: {dups[:5]}')

    idx = a.index.union(p.index)
    a = a.reindex(idx)
    p = p.reindex(idx)

    out = pd.DataFrame(index=idx)
    out.index.name = s.ID
    for col in s.TAXONOMY:
        out[col] = a[col].fillna(p[col])
    for col in s.MEASURED:
        out[col] = geomean_of_available(a[col], p[col])
    in_a = idx.isin(anage[s.ID])
    in_p = idx.isin(pantheria[s.ID])
    out['source'] = np.select([in_a & in_p, in_a], ['both', 'anage'], 'pantheria')
    if 'source_name' in a:
        out['anage_name'] = a['source_name']
        out['pantheria_name'] = p['source_name']
    out[s.GROUP] = s.WILD
    return out.reset_index()


def single_source_mammals(df, source, upham_taxonomy=None):
    """One cleaned wild database on its own (e.g. Ernest 2003), shaped like
    merge_mammals' output: names standardized to Upham et al. 2019 (original
    name in `<source>_name`), `source` set to the database name.

    Two records that standardize to one name are combined like the merge:
    geometric mean of each trait over the records that have it.
    """
    df = df.copy()
    if upham_taxonomy is not None:
        df = standardize_names(df, upham_taxonomy).rename(columns={'source_name': f'{source}_name'})
    if df[s.ID].duplicated().any():
        def gmean(x):
            x = x[x > 0]
            if len(x) <= 1:   # a lone value passes through unchanged, as in the merge
                return x.iloc[0] if len(x) else np.nan
            return np.exp(np.log(x).mean())
        traits = df.groupby(s.ID, sort=False)[s.MEASURED].agg(gmean)
        df = df.drop_duplicates(s.ID).set_index(s.ID)
        df[s.MEASURED] = traits.loc[df.index]
        df = df.reset_index()
    df['source'] = source
    df[s.GROUP] = s.WILD
    return df.reset_index(drop=True)


def keep_placental(df, log):
    return f.drop_rows(df, df['order'].isin(METATHERIAN_ORDERS),
                       'not placental (marsupial or monotreme)', log)
