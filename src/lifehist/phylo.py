"""Inputs and reporting for the taxonomy-based phylogenetic fits (scripts/phylo_fit.R).

The tree itself is built in R from the order/family/genus/tip columns of the
table made here. Livestock breeds have no phylogeny, so each livestock species
is one tip: the geometric mean of each trait over its breeds.
"""

import numpy as np
import pandas as pd

from . import schema as s
from .fit import FIT_TRAITS, TRAIT_NAMES

# Below this |r|, RMA slopes aren't reported (see phylo_markdown).
MIN_R_FOR_RMA = 0.5

TIP_COLS = ['tip', 'order', 'family', 'genus', 'source', s.ADULT_MASS] + FIT_TRAITS


def _geomean(x):
    x = x[x > 0]
    return np.exp(np.log(x).mean()) if len(x) else np.nan


def livestock_tips(livestock, taxonomy):
    """One row per livestock species, traits = geometric mean over breeds."""
    rows = []
    for species, d in livestock.groupby(s.GROUP):
        tax = taxonomy[species]
        row = dict(tip=f"{tax['binomial']} (domestic)", order=tax['order'],
                   family=tax['family'], genus=tax['genus'], source='livestock',
                   n_breeds=len(d))
        for col in [s.ADULT_MASS] + FIT_TRAITS:
            row[col] = _geomean(d[col].dropna())
        rows.append(row)
    return pd.DataFrame(rows)


def tip_table(mammals, livestock, taxonomy):
    wild = mammals.rename(columns={s.ID: 'tip'}).assign(source='wild')
    tips = pd.concat([wild[TIP_COLS], livestock_tips(livestock, taxonomy)[TIP_COLS]],
                     ignore_index=True)
    if not tips.tip.is_unique:
        raise ValueError('tip names are not unique')
    missing = tips[['order', 'family', 'genus']].isna().any(axis=1)
    if missing.any():
        raise ValueError(f'tips missing taxonomy: {tips.tip[missing].tolist()[:5]}')
    return tips


def phylo_markdown(fits):
    lines = [
        'Exponent b of Y = a · M^b vs. adult body mass M, with and without accounting '
        'for relatedness. The tree is built from taxonomy (order/family/genus/species) '
        "with Grafen's branch lengths, so it is only a rough proxy for a real "
        'phylogeny. Livestock: one tip per species (geometric mean over breeds). '
        'OLS/PGLS regress log Y on log M; RMA and phylogenetic RMA are symmetric, like '
        "the ODR fits in power_law_fits.md. λ: Pagel's lambda (0 = no phylogenetic "
        'signal in the residuals, 1 = Brownian motion on the tree). ± is 1.96 SE. '
        'r: correlation, without and with relatedness accounted for. RMA slopes are '
        f'shown as "–" where |r| < {MIN_R_FOR_RMA}: RMA is then just the ratio of '
        'the two spreads and says nothing about the relationship.',
        '',
        '| Trait | Data | N | OLS | PGLS | PGLS λ | r | RMA | Phylo. r | Phylo. RMA |',
        '|---|---|---:|---|---|---:|---:|---:|---:|---:|',
    ]
    for _, f in fits.iterrows():
        rma = f'{f.rma_slope:.3f}' if abs(f.r) >= MIN_R_FOR_RMA else '–'
        prma = f'{f.prma_slope:.3f}' if abs(f.prma_r) >= MIN_R_FOR_RMA else '–'
        lines.append(
            f'| {TRAIT_NAMES.get(f.trait, f.trait)} | {f.subset} | {f.n} '
            f'| {f.ols_slope:.3f} ± {1.96 * f.ols_se:.3f} '
            f'| {f.pgls_slope:.3f} ± {1.96 * f.pgls_se:.3f} | {f.pgls_lambda:.2f} '
            f'| {f.r:+.2f} | {rma} | {f.prma_r:+.2f} | {prma} |')
    return '\n'.join(lines) + '\n'
