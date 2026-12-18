"""Figures for the fecundity calculation. Fits are read from fits.csv, not recomputed."""

import numpy as np
import pandas as pd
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


# Phylogenetic fits drawn in panel E of the calculation figure: (method, style).
PHYLO_LINES = [('PGLS', dict(color='tab:orange', ls='-', lw=1.4)),
               ('phylo. RMA', dict(color='tab:green', ls='-.', lw=1.4))]
PHYLO_TREE = 'upham2019'


def add_phylo_fits(ax, all_fits, trait, xs, odr_exponent):
    """Draw the phylogenetic fits (wild + livestock species, Upham tree) on ax."""
    handles = [plt.Line2D([], [], color='k', ls='--', lw=1,
                          label=f'ODR, no phylogeny: b = {odr_exponent:.2f}')]
    for method, style in PHYLO_LINES:
        row = all_fits[(all_fits.trait == trait) & (all_fits.tree == PHYLO_TREE)
                       & (all_fits.subset == 'wild + livestock') & (all_fits.method == method)]
        if len(row) != 1:
            raise KeyError(f'expected one {method} fit for {trait}, found {len(row)}')
        f = row.iloc[0]
        (line,) = ax.plot(xs, f.prefactor * xs ** f.exponent, zorder=3, **style,
                          label=f'{method}, Upham tree: b = {f.exponent:.2f}')
        handles.append(line)
    ax.legend(handles=handles, fontsize=7, loc='lower right', framealpha=0.85,
              title='fits', title_fontsize=7)


def calculation_figure(mammals, livestock, fits, livestock_species, all_fits=None):
    """The calculation as two equations, one per row:

        A litter size  x  B litters/yr  =  C young/yr
        D neonate mass x  C young/yr    =  E young mass rate

    With all_fits (tables/all_fits.csv), panel E also shows the phylogenetic
    fits (PGLS and phylogenetic RMA on the Upham et al. 2019 tree).
    """
    pal = palette(livestock_species)
    fig = plt.figure(figsize=(12, 8.6))
    gs = GridSpec(2, 5, figure=fig, width_ratios=[1, 0.3, 1, 0.3, 1],
                  hspace=0.45, wspace=0.0, left=0.06, right=0.985, top=0.91, bottom=0.08)
    ax_lit = fig.add_subplot(gs[0, 0])
    ax_lpy = fig.add_subplot(gs[0, 2])
    ax_ypy = fig.add_subplot(gs[0, 4])
    ax_neo = fig.add_subplot(gs[1, 0])
    ax_ref = fig.add_subplot(gs[1, 2])   # stands for "young/yr from C"
    ax_out = fig.add_subplot(gs[1, 4])

    fig.suptitle('Young mass rate = neonate mass × litter size × litters per year',
                 fontsize=13)
    trait_panel(ax_lit, mammals, livestock, s.LITTER_SIZE, fits, pal, 'A')
    trait_panel(ax_lpy, mammals, livestock, s.LITTERS_PER_YEAR, fits, pal, 'B')
    trait_panel(ax_ypy, mammals, livestock, s.YOUNG_PER_YEAR, fits, pal, 'C')
    trait_panel(ax_neo, mammals, livestock, s.NEONATE_MASS, fits, pal, 'D', legend=True)
    trait_panel(ax_out, mammals, livestock, s.YOUNG_MASS_RATE, fits, pal, 'E')
    ax_out.set_xlabel(ADULT_MASS_LABEL, fontsize=9)
    if all_fits is not None:
        # Same x range as the ODR line: the data with a young mass rate.
        x = pd.concat([d.loc[d[s.YOUNG_MASS_RATE] > 0, s.ADULT_MASS]
                       for d in (mammals, livestock)]).dropna()
        xs = np.logspace(np.log10(x.min()), np.log10(x.max()), 50)
        lims = ax_out.get_xlim(), ax_out.get_ylim()
        add_phylo_fits(ax_out, all_fits, s.YOUNG_MASS_RATE, xs,
                       _fit_row(fits, s.YOUNG_MASS_RATE).exponent)
        ax_out.set_xlim(lims[0])
        ax_out.set_ylim(lims[1])

    ax_lpy.text(0.97, 0.03,
                'mammals: reported litters/yr,\nelse 365 / interbirth interval (d)\n'
                'livestock: 365 / parturition interval (d)',
                transform=ax_lpy.transAxes, ha='right', va='bottom', fontsize=6,
                color='0.3')

    # Placeholder for C in the bottom equation, with the exponents adding up.
    fit = fits[fits.subset == 'combined'].set_index('trait').exponent
    ax_ref.axis('off')
    ax_ref.text(0.5, 0.5,
                'young per year\n(C)\n\n'
                f'exponents add:\n{fit[s.NEONATE_MASS]:.2f} + ({fit[s.YOUNG_PER_YEAR]:.2f})'
                f' = {fit[s.NEONATE_MASS] + fit[s.YOUNG_PER_YEAR]:.2f}\n'
                f'vs. {fit[s.YOUNG_MASS_RATE]:.2f} fitted in E\n'
                '(fits use different species)',
                transform=ax_ref.transAxes, ha='center', va='center', fontsize=9,
                color='0.25', bbox=dict(boxstyle='round,pad=0.8', facecolor='0.96',
                                        edgecolor='0.6'))

    for row in [(ax_lit, ax_lpy, ax_ypy), (ax_neo, ax_ref, ax_out)]:
        for left, right, sym in [(row[0], row[1], '×'), (row[1], row[2], '=')]:
            l, r = left.get_position(), right.get_position()
            # Just right of the left panel, clear of the right panel's y-label.
            x = l.x1 + 0.018 if left is not ax_ref else (l.x1 + r.x0) / 2 - 0.012
            fig.text(x, (l.y0 + l.y1) / 2, sym, ha='center', va='center',
                     fontsize=22, color='0.3')

    # Arrow carrying young/yr (C) down into the bottom equation.
    # Runs from below C's left edge to the top of the box, staying left of E.
    c, ref = ax_ypy.get_position(), ax_ref.get_position()
    fig.patches.append(FancyArrowPatch(
        (c.x0 - 0.01, c.y0 - 0.065),
        ((ref.x0 + ref.x1) / 2, (ref.y0 + ref.y1) / 2 + 0.09),
        transform=fig.transFigure, arrowstyle='-|>', mutation_scale=18, lw=1.8,
        color='0.4'))
    return fig


def young_mass_rate_figure(mammals, livestock, fits, livestock_species):
    """Young mass rate vs. adult mass alone."""
    fig, ax = plt.subplots(figsize=(5, 4.5))
    trait_panel(ax, mammals, livestock, s.YOUNG_MASS_RATE, fits,
                palette(livestock_species), legend=True, size=14)
    ax.set_xlabel(ADULT_MASS_LABEL, fontsize=9)
    fig.tight_layout()
    return fig


def _partial_log_corr(x, y, z):
    """Pearson r of log x and log y, raw and after regressing out log z from each."""
    lx, ly, lz = np.log(x), np.log(y), np.log(z)
    rx = lx - np.polyval(np.polyfit(lz, lx, 1), lz)
    ry = ly - np.polyval(np.polyfit(lz, ly, 1), lz)
    return np.corrcoef(lx, ly)[0, 1], np.corrcoef(rx, ry)[0, 1]


def litter_tradeoff_figure(mammals, livestock, fits, livestock_species):
    """Litter size vs. litters per year, with lines of constant young per year.

    If larger litters exactly compensated for fewer litters, points would lie
    along one of the dotted lines (slope -1 on log-log axes). Panel B colors
    the same points by adult mass. Titles give the log-log correlation, raw and
    with adult mass regressed out of both traits.
    """
    from matplotlib.colors import LogNorm

    pal = palette(livestock_species)
    both = pd.concat([mammals, livestock], ignore_index=True)
    both = both[(both[s.LITTERS_PER_YEAR] > 0) & (both[s.LITTER_SIZE] > 0)]
    with_mass = both[both[s.ADULT_MASS] > 0]
    r, r_partial = _partial_log_corr(with_mass[s.LITTERS_PER_YEAR],
                                     with_mass[s.LITTER_SIZE], with_mass[s.ADULT_MASS])
    xlim = (both[s.LITTERS_PER_YEAR].min() / 1.3, both[s.LITTERS_PER_YEAR].max() * 1.3)
    ylim = (both[s.LITTER_SIZE].min() / 1.3, both[s.LITTER_SIZE].max() * 1.3)

    fig, axs = plt.subplots(1, 2, figsize=(10, 4.8))
    for ax in axs:
        ax.set_xscale('log')
        ax.set_yscale('log')
        xs = np.logspace(np.log10(xlim[0]), np.log10(xlim[1]), 50)
        for ypy in [0.3, 1, 3, 10, 30, 100]:
            ax.plot(xs, ypy / xs, color='0.7', lw=0.8, ls=':', zorder=0)
            # Label each line where it leaves the plot: the top edge, or else
            # the left edge.
            y_lab = ylim[1] / 1.12
            x_lab = ypy / y_lab
            if x_lab <= xlim[0] * 1.1:
                x_lab = xlim[0] * 1.12
                y_lab = ypy / x_lab
            if x_lab < xlim[1] / 1.1 and ylim[0] * 1.05 < y_lab <= ylim[1]:
                ax.text(x_lab, y_lab, f' {ypy:g}/yr', fontsize=7, color='0.45',
                        ha='left', va='center',
                        bbox=dict(facecolor='w', edgecolor='none', pad=0.5, alpha=0.8))
        ax.set_xlim(xlim)
        ax.set_ylim(ylim)
        ax.set_xlabel('Litters per year (1/yr)', fontsize=9)
        ax.set_ylabel('Litter size (young)', fontsize=9)
        ax.tick_params(labelsize=8)

    ax = axs[0]
    for name in [s.WILD] + list(livestock_species):
        d = both[both[s.GROUP] == name]
        wild = name == s.WILD
        ax.scatter(d[s.LITTERS_PER_YEAR], d[s.LITTER_SIZE], s=12, color=pal[name],
                   edgecolor='none' if wild else 'w', linewidth=0.3,
                   alpha=0.6 if wild else 0.85, label=f'{name} (N={len(d)})')
    ax.legend(fontsize=7, loc='lower right', framealpha=0.85, markerscale=1.5)
    ax.set_title('A', loc='left', fontsize=11, fontweight='bold')
    ax.set_title(f'r = {r:+.2f}; given adult mass r = {r_partial:+.2f}; N = {len(with_mass)}',
                 fontsize=9)
    ax.text(0.03, 0.03, 'dotted: constant young/yr\n(exact compensation = slope -1)',
            transform=ax.transAxes, fontsize=7, color='0.4', va='bottom')

    ax = axs[1]
    d = with_mass.sort_values(s.ADULT_MASS)
    sc = ax.scatter(d[s.LITTERS_PER_YEAR], d[s.LITTER_SIZE], c=d[s.ADULT_MASS], s=12,
                    cmap='viridis', norm=LogNorm(), edgecolor='none', alpha=0.8)
    fig.colorbar(sc, ax=ax, label='Adult body mass (g)')
    ax.set_title('B', loc='left', fontsize=11, fontweight='bold')
    ax.set_title('colored by adult mass', fontsize=9)
    fig.tight_layout()
    return fig
