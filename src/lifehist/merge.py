"""Merge AnAge and PanTHERIA into one table of wild mammals."""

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


def merge_mammals(anage, pantheria):
    """Outer join on binomial name (exact match).

    Numeric traits: geometric mean of the two databases where both have a
    value, otherwise whichever value exists. Taxonomy: AnAge where available
    (more recent), otherwise PanTHERIA. `source` records which databases had
    the species.
    """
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
    out[s.GROUP] = s.WILD
    return out.reset_index()


def keep_placental(df, log):
    return f.drop_rows(df, df['order'].isin(METATHERIAN_ORDERS),
                       'not placental (marsupial or monotreme)', log)
