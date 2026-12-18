"""Figures for the fecundity calculation. Fits are read from fits.csv, not recomputed."""

import numpy as np
import seaborn as sns
from matplotlib import pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyArrowPatch

from . import schema as s

LABELS = {
    s.NEONATE_MASS: 'Neonate body mass (g)',
    s.LITTER_SIZE: 'Litter size (young)',
    s.LITTERS_PER_YEAR: 'Litters per year (1/yr)',
    s.YOUNG_PER_YEAR: 'Young per year',
    s.YOUNG_MASS_RATE: 'Young mass rate (g/yr)',
}
ADULT_MASS_LABEL = 'Adult body mass (g)\n(livestock: female where available)'


def palette(livestock_species):
    pal = dict(zip(livestock_species, sns.color_palette('icefire', n_colors=5)))
    pal[s.WILD] = sns.color_palette('Greys')[2]
    return pal


def _fit_row(fits, trait, subset='combined'):
    row = fits[(fits.trait == trait) & (fits.subset == subset)]
    if len(row) != 1:
        raise KeyError(f'expected one fit for {trait}/{subset}, found {len(row)}')
    return row.iloc[0]


def trait_panel(ax, mammals, livestock, trait, fits, pal, label=None,
                legend=False, size=12):
    """Scatter one trait vs. adult mass: wild mammals grey, livestock by species."""
    ax.set_xscale('log')
    ax.set_yscale('log')
    groups = [(s.WILD, mammals)] + [(sp, livestock[livestock[s.GROUP] == sp])
                                    for sp in livestock[s.GROUP].unique()]
    for name, d in groups:
        d = d[(d[s.ADULT_MASS] > 0) & (d[trait] > 0)]
        wild = name == s.WILD
        ax.scatter(d[s.ADULT_MASS], d[trait], s=size, color=pal[name],
                   edgecolor='none' if wild else 'w', linewidth=0.3,
                   alpha=0.7 if wild else 0.85, label=f'{name} (N={len(d)})')

    fit = _fit_row(fits, trait)
    both = np.concatenate([mammals.loc[mammals[trait] > 0, s.ADULT_MASS].dropna(),
                           livestock.loc[livestock[trait] > 0, s.ADULT_MASS].dropna()])
    xs = np.logspace(np.log10(both.min()), np.log10(both.max()), 50)
    ax.plot(xs, fit.prefactor * xs ** fit.exponent, color='k', lw=1, ls='--')

    if label:
        ax.set_title(label, loc='left', fontsize=11, fontweight='bold')
    ax.set_title(f'Y ≈ {fit.prefactor:.2g} $X^{{{fit.exponent:.2f}}}$', fontsize=9)
    ax.text(0.03, 0.97, f'N = {fit.n}\nR = {fit.r:.2f}', transform=ax.transAxes,
            va='top', fontsize=7,
            bbox=dict(facecolor='w', alpha=0.6, edgecolor='0.6', lw=0.5))
    ax.set_xlabel('Adult body mass (g)', fontsize=9)
    ax.set_ylabel(LABELS[trait], fontsize=9)
    ax.tick_params(labelsize=8)
    if legend:
        ax.legend(fontsize=7, loc='lower right', framealpha=0.8, markerscale=1.5)


def calculation_figure(mammals, livestock, fits, livestock_species):
    """Source traits (A-C) multiplied together give the young mass rate (D)."""
    pal = palette(livestock_species)
    fig = plt.figure(figsize=(11, 8.5))
    gs = GridSpec(2, 5, figure=fig, height_ratios=[1, 1.25],
                  width_ratios=[1, 0.32, 1, 0.32, 1],
                  hspace=0.55, wspace=0.0, left=0.07, right=0.98, top=0.92, bottom=0.08)
    ax_neo = fig.add_subplot(gs[0, 0])
    ax_lit = fig.add_subplot(gs[0, 2])
    ax_lpy = fig.add_subplot(gs[0, 4])
    ax_out = fig.add_subplot(gs[1, 1:4])

    fig.suptitle('Young mass rate = neonate mass × litter size × litters per year',
                 fontsize=13)
    trait_panel(ax_neo, mammals, livestock, s.NEONATE_MASS, fits, pal, 'A', legend=True)
    trait_panel(ax_lit, mammals, livestock, s.LITTER_SIZE, fits, pal, 'B')
    trait_panel(ax_lpy, mammals, livestock, s.LITTERS_PER_YEAR, fits, pal, 'C')
    trait_panel(ax_out, mammals, livestock, s.YOUNG_MASS_RATE, fits, pal, 'D',
                legend=True, size=16)
    ax_out.set_xlabel(ADULT_MASS_LABEL, fontsize=9)

    ax_lpy.text(0.97, 0.03,
                'mammals: reported litters/yr,\nelse 365 / interbirth interval (d)\n'
                'livestock: 365 / parturition interval (d)',
                transform=ax_lpy.transAxes, ha='right', va='bottom', fontsize=6,
                color='0.3')

    for left in (ax_neo, ax_lit):
        pos = left.get_position()
        fig.text(pos.x1 + 0.022, (pos.y0 + pos.y1) / 2, '×', ha='center',
                 va='center', fontsize=22, color='0.3')
    top, bottom = ax_lit.get_position(), ax_out.get_position()
    x_mid = (bottom.x0 + bottom.x1) / 2
    fig.patches.append(FancyArrowPatch(
        (x_mid, top.y0 - 0.07), (x_mid, bottom.y1 + 0.035),
        transform=fig.transFigure, arrowstyle='-|>', mutation_scale=20, lw=2,
        color='0.3'))
    return fig


def young_mass_rate_figure(mammals, livestock, fits, livestock_species):
    """Young mass rate vs. adult mass alone."""
    fig, ax = plt.subplots(figsize=(5, 4.5))
    trait_panel(ax, mammals, livestock, s.YOUNG_MASS_RATE, fits,
                palette(livestock_species), legend=True, size=14)
    ax.set_xlabel(ADULT_MASS_LABEL, fontsize=9)
    fig.tight_layout()
    return fig
