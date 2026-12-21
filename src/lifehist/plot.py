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
ADULT_MASS_NOTE = {'sex_mean': 'livestock: mean of male and female',
                   'female': 'livestock: female where available'}


def adult_mass_label(livestock):
    """x label for adult mass, noting how livestock mass was defined."""
    mode = 'sex_mean' if (livestock['adult_mass_source'] == 'sex_mean').any() else 'female'
    return f'Adult body mass (g)\n({ADULT_MASS_NOTE[mode]})'


def palette(livestock_species):
    pal = dict(zip(livestock_species, sns.color_palette('icefire', n_colors=5)))
    pal[s.WILD] = sns.color_palette('Greys')[2]
    return pal


# Traits that depend on litters per year; for these, wild species whose
# litters/yr was calculated as 365 / interbirth interval get open markers.
DEPENDS_ON_LITTERS_PER_YEAR = {s.LITTERS_PER_YEAR, s.YOUNG_PER_YEAR, s.YOUNG_MASS_RATE}
FROM_INTERVAL = 'interval'
OPEN_EDGE = '0.35'  # edge colour of open (calculated) grey markers
REPORTED_LABEL = 'litters/yr reported'
INTERVAL_LABEL = 'litters/yr from interval'


def wild_scatter(ax, d, x, y, color, size, alpha, split, label=s.WILD, **kw):
    """Scatter wild mammals. With split, species whose litters/yr came from the
    interbirth interval are drawn as open circles, the rest filled."""
    if not split:
        return ax.scatter(d[x], d[y], s=size, color=color, edgecolor='none',
                          alpha=alpha, label=f'{label} (N={len(d)})', **kw)
    calc = d[s.LITTERS_PER_YEAR_SOURCE] == FROM_INTERVAL
    ax.scatter(d.loc[~calc, x], d.loc[~calc, y], s=size, color=color,
               edgecolor='none', alpha=alpha,
               label=f'{label}, {REPORTED_LABEL} (N={(~calc).sum()})', **kw)
    ax.scatter(d.loc[calc, x], d.loc[calc, y], s=size, facecolor='none',
               edgecolor=OPEN_EDGE, linewidth=0.6, alpha=0.9,
               label=f'{label}, {INTERVAL_LABEL} (N={calc.sum()})', **kw)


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
        if name == s.WILD:
            wild_scatter(ax, d, s.ADULT_MASS, trait, pal[name], size, 0.7,
                         split=trait in DEPENDS_ON_LITTERS_PER_YEAR)
            continue
        ax.scatter(d[s.ADULT_MASS], d[trait], s=size, color=pal[name],
                   edgecolor='w', linewidth=0.3, alpha=0.85,
                   label=f'{name} (N={len(d)})')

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


# GLEAM regional defaults on panel E of the calculation figure. Cattle: one
# marker per region (square dairy, diamond beef); pigs: a bar per region and
# system spanning the litter-size range, nudged left/right by system so the
# systems with equal sow mass don't overlap.
GLEAM_EDGE = '0.1'
GLEAM_CATTLE = {'dairy': dict(marker='s', s=16), 'beef': dict(marker='D', s=13)}
GLEAM_PIG_NUDGE = {'backyard': 1.0, 'intermediate': 0.93, 'industrial': 1.07}


def add_gleam(ax, gleam, pal):
    """Draw GLEAM regional defaults (results/gleam.csv) on ax; returns legend handles."""
    lo, hi = 'young_mass_rate_lo_g_per_yr', 'young_mass_rate_hi_g_per_yr'
    handles = []
    cattle = gleam[gleam.species == 'Cattle']
    for system, style in GLEAM_CATTLE.items():
        d = cattle[cattle.system == system]
        ax.scatter(d[s.ADULT_MASS], d[hi], facecolor=pal['Cattle'], edgecolor=GLEAM_EDGE,
                   linewidth=0.7, zorder=5, **style)
        handles.append(plt.Line2D([], [], ls='', marker=style['marker'], markersize=4.5,
                                  color=pal['Cattle'], markeredgecolor=GLEAM_EDGE,
                                  label=f'GLEAM {system} cattle ({len(d)})'))
    pigs = gleam[gleam.species == 'Pig'].drop_duplicates(['system', s.ADULT_MASS, lo, hi])
    for _, r in pigs.iterrows():
        x = r[s.ADULT_MASS] * GLEAM_PIG_NUDGE[r.system]
        for color, lw in [(GLEAM_EDGE, 2.6), (pal['Pig'], 1.4)]:
            ax.plot([x, x], [r[lo], r[hi]], color=color, lw=lw, zorder=5,
                    solid_capstyle='butt')
    if len(pigs):
        ls = gleam.loc[gleam.species == 'Pig', ['litter_size_lo', 'litter_size_hi']].iloc[0]
        handles.append(plt.Line2D([], [], color=pal['Pig'], lw=2,
                                  label=f'GLEAM pigs, 3 systems\n({ls.iloc[0]:g}–{ls.iloc[1]:g} piglets/litter)'))
    return handles


# Vetted commercial records (results/vetted_livestock.csv) on panel E: a star
# per record, coloured by species. Adult mass is the female weight only.
VETTED_STYLE = dict(marker='*', s=70, edgecolor=GLEAM_EDGE, linewidth=0.6, zorder=6)
VETTED_LABELS = {'Cattle': 'vetted beef cows, USDA\nMARC ({n}; female mass)',
                 'Pig': 'vetted sows, DK & IE\n({n}; female mass)',
                 'Rabbit': 'vetted does, FR\n({n}; female mass)'}


def add_vetted(ax, vetted, pal):
    """Draw vetted records on ax; returns legend handles."""
    handles = []
    for species, d in vetted.groupby('species', sort=False):
        ax.scatter(d[s.ADULT_MASS], d[s.YOUNG_MASS_RATE], facecolor=pal[species],
                   **VETTED_STYLE)
        label = VETTED_LABELS.get(species, f'{species} ({{n}})').format(n=len(d))
        handles.append(plt.Line2D([], [], ls='', marker='*', markersize=8.5,
                                  color=pal[species], markeredgecolor=GLEAM_EDGE,
                                  markeredgewidth=0.6, label=label))
    return handles


def _source_key(color, reported='litters/yr reported',
                interval='365 / interbirth interval', with_interval=True):
    """Legend handles for filled (reported) vs. open (calculated) wild markers.
    with_interval=False leaves out the open marker (e.g. Ernest 2003, which
    reports litters/yr and has no intervals)."""
    handles = [plt.Line2D([], [], ls='', marker='o', markersize=4, color=color,
                          markeredgecolor='none', label=reported)]
    if with_interval:
        handles.append(plt.Line2D([], [], ls='', marker='o', markersize=4,
                                  markerfacecolor='none', markeredgecolor=OPEN_EDGE,
                                  markeredgewidth=0.7, label=interval))
    return handles


def _any_from_interval(mammals):
    return (mammals[s.LITTERS_PER_YEAR_SOURCE] == FROM_INTERVAL).any()


def calculation_figure(mammals, livestock, fits, livestock_species, all_fits=None,
                       gleam=None, vetted=None):
    """The calculation as two equations, one per row:

        A litter size  x  B litters/yr  =  C young/yr
        D neonate mass x  C young/yr    =  E young mass rate

    With all_fits (tables/all_fits.csv), panel E also shows the phylogenetic
    fits (PGLS and phylogenetic RMA on the Upham et al. 2019 tree). With gleam
    (results/gleam.csv), panel E also shows FAO GLEAM regional cattle and pig
    defaults for comparison. With vetted (results/vetted_livestock.csv),
    panel E also shows the vetted commercial beef cattle and pig records
    (female adult mass).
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
    ax_out.set_xlabel(adult_mass_label(livestock), fontsize=9)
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
    have_gleam = gleam is not None and len(gleam)
    have_vetted = vetted is not None and len(vetted)
    if have_gleam or have_vetted:
        lims = ax_out.get_xlim(), ax_out.get_ylim()
        fits_legend = ax_out.get_legend()
        handles = []
        if have_gleam:
            handles += add_gleam(ax_out, gleam, pal)
        if have_vetted:
            handles += add_vetted(ax_out, vetted, pal)
        title = 'FAO GLEAM defaults' if not have_vetted else 'reference data'
        # Two columns in the empty band at the top, right of the N / R box
        # (rabbit records at 2-5 kg sit where a corner legend would be).
        ax_out.legend(handles=handles, fontsize=5.5, loc='upper left', ncol=2,
                      bbox_to_anchor=(0.19, 1.0), framealpha=0.85,
                      title=title, title_fontsize=6, columnspacing=0.8,
                      handletextpad=0.3, borderpad=0.4)
        if fits_legend is not None:
            ax_out.add_artist(fits_legend)
        ax_out.set_xlim(lims[0])
        ax_out.set_ylim(lims[1])

    ax_lpy.legend(handles=_source_key(pal[s.WILD], with_interval=_any_from_interval(mammals)),
                  fontsize=6.5, loc='lower left',
                  framealpha=0.85, title='wild mammals', title_fontsize=6.5)
    ax_lpy.text(0.97, 0.03, 'livestock: 365 / parturition\ninterval (d)',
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
    ax.set_xlabel(adult_mass_label(livestock), fontsize=9)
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

    fig, axs = plt.subplots(1, 2, figsize=(10, 5.6))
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
        if name == s.WILD:
            wild_scatter(ax, d, s.LITTERS_PER_YEAR, s.LITTER_SIZE, pal[name], 12, 0.6,
                         split=True)
            continue
        ax.scatter(d[s.LITTERS_PER_YEAR], d[s.LITTER_SIZE], s=12, color=pal[name],
                   edgecolor='w', linewidth=0.3, alpha=0.85, label=f'{name} (N={len(d)})')
    ax.legend(fontsize=7, loc='upper center', bbox_to_anchor=(0.5, -0.13), ncol=2,
              frameon=False, markerscale=1.5)
    ax.set_title('A', loc='left', fontsize=11, fontweight='bold')
    ax.set_title(f'r = {r:+.2f}; given adult mass r = {r_partial:+.2f}; N = {len(with_mass)}',
                 fontsize=9)
    ax.text(0.03, 0.03, 'dotted: constant young/yr\n(exact compensation = slope -1)',
            transform=ax.transAxes, fontsize=7, color='0.4', va='bottom')

    ax = axs[1]
    d = with_mass.sort_values(s.ADULT_MASS)
    norm = LogNorm(d[s.ADULT_MASS].min(), d[s.ADULT_MASS].max())
    calc = (d[s.GROUP] == s.WILD) & (d[s.LITTERS_PER_YEAR_SOURCE] == FROM_INTERVAL)
    sc = ax.scatter(d.loc[~calc, s.LITTERS_PER_YEAR], d.loc[~calc, s.LITTER_SIZE],
                    c=d.loc[~calc, s.ADULT_MASS], s=12, cmap='viridis', norm=norm,
                    edgecolor='none', alpha=0.8)
    ax.scatter(d.loc[calc, s.LITTERS_PER_YEAR], d.loc[calc, s.LITTER_SIZE], s=12,
               facecolor='none', linewidth=0.7,
               edgecolor=plt.get_cmap('viridis')(norm(d.loc[calc, s.ADULT_MASS])))
    fig.colorbar(sc, ax=ax, label='Adult body mass (g)')
    ax.legend(handles=_source_key('0.5', reported='reported (or livestock)',
                                  interval='wild, 365 / interbirth interval',
                                  with_interval=calc.any()),
              fontsize=7, loc='upper center', bbox_to_anchor=(0.5, -0.13), ncol=2,
              frameon=False, title='litters/yr', title_fontsize=7)
    ax.set_title('B', loc='left', fontsize=11, fontweight='bold')
    ax.set_title('colored by adult mass', fontsize=9)
    fig.tight_layout()
    return fig


# Presentation figure ----------------------------------------------------------

# First three slots of the validated categorical palette (pass all-pairs CVD
# checks on white); sheep and goats share a slot so a scatter needs only three.
TALK_GROUPS = [('cattle', ['Cattle'], '#257de0'),
               ('pigs', ['Pig'], '#f47230'),
               ('sheep &\ngoats', ['Sheep', 'Goat'], '#00b894'),
               ('rabbits', ['Rabbit'], '#c2408f')]
# Wild-mammal trend line: phylogenetic RMA on the Upham et al. 2019 tree,
# wild species only (tables/all_fits.csv).
TALK_TREND = dict(subset='wild', tree=PHYLO_TREE, method='phylo. RMA')
# Fits of young mass rate vs. adult mass (wild data) drawn on the per-mass talk
# figure, to show how much the trend depends on the method:
# (all_fits tree, method, legend label, dashes).
TALK_PER_MASS_FITS = [(PHYLO_TREE, 'phylo. RMA', 'phylo. RMA', (4, 2)),
                      (PHYLO_TREE, 'PGLS', 'PGLS', (1, 1.3)),
                      ('none', 'ODR', 'ODR (no tree)', (5, 1.5, 1, 1.5))]
TALK_WILD_COLOR = '#b4b4b4'
TALK_TEXT = '#191919'
TALK_MUTED = '#666666'
# Triangles are drawn larger: at equal size they cover less area than circles.
# Estimates are a slightly darker grey than reported data.
TALK_REPORTED = dict(marker='o', s=6, color=TALK_WILD_COLOR, edgecolor='w',
                     linewidth=0.3, alpha=0.9)
TALK_ESTIMATED = dict(marker='^', s=10, color='#8c8c8c', edgecolor='w',
                      linewidth=0.3, alpha=0.9)


def _mass_formatter(unit_suffix=''):
    """Tick labels in g / kg / t, so nobody has to read powers of ten."""
    from matplotlib.ticker import FuncFormatter
    names = {0: '1 g', 1: '10 g', 2: '100 g', 3: '1 kg', 4: '10 kg', 5: '100 kg',
             6: '1 t', 7: '10 t', 8: '100 t'}

    def fmt(v, _):
        e = int(round(np.log10(v))) if v > 0 else None
        return names.get(e, '') + (unit_suffix if e in names else '')
    return FuncFormatter(fmt)


def talk_mass_label(mammals, livestock):
    """'adult female body mass' when both wild (Ernest 2003) and livestock
    masses are the female's, else 'adult body mass'."""
    wild_female = 'source' in mammals and (mammals['source'] == 'ernest').all()
    livestock_female = not (livestock['adult_mass_source'] == 'sex_mean').any()
    return 'adult female body mass' if wild_female and livestock_female else 'adult body mass'


def _percent_formatter():
    """Tick labels for a fraction as a percent: 0.001 -> '0.1%', 1 -> '100%'."""
    from matplotlib.ticker import FuncFormatter

    def fmt(v, _):
        if v <= 0:
            return ''
        p = 100 * v
        return f'{p:.0f}%' if p >= 1 else f'{p:g}%'
    return FuncFormatter(fmt)


def young_mass_rate_per_mass_talk_figure(mammals, livestock, fits, livestock_species,
                                         all_fits=None, size_in=2.5):
    """The talk figure with the y axis divided by adult mass: offspring mass per
    year as a percent of the mother's mass, with several fits of the rate
    (TALK_PER_MASS_FITS) drawn as a * M^(b - 1).

    The fits are of the rate, not of rate / M: dividing by M puts the error in
    adult mass on both axes, which biases errors-in-variables fits (ODR, RMA)
    toward a spurious negative slope."""
    return young_mass_rate_talk_figure(mammals, livestock, fits, livestock_species,
                                       all_fits=all_fits, size_in=size_in, per_mass=True)


def young_mass_rate_talk_figure(mammals, livestock, fits, livestock_species,
                                all_fits=None, size_in=2.5, per_mass=False):
    """Young mass rate vs. adult mass for slides: 2.5 x 2.5 in, plain-language
    lower-case labels, units in the tick labels, livestock labelled directly,
    and the wild-mammal trend (phylogenetic RMA, TALK_TREND) that the livestock
    are compared against. Needs all_fits (tables/all_fits.csv).

    per_mass=True divides the y values, and the trend, by adult mass."""
    if all_fits is None:
        raise ValueError('the talk figure needs all_fits for its trend line')
    def get_fit(tree, method):
        f = all_fits[(all_fits.trait == s.YOUNG_MASS_RATE) & (all_fits.subset == TALK_TREND['subset'])
                     & (all_fits.tree == tree) & (all_fits.method == method)]
        if len(f) != 1:
            raise KeyError(f'expected one young mass rate {tree} {method} fit, found {len(f)}')
        return f.iloc[0]

    # (fit, legend label, dash pattern) for each trend line.
    if per_mass:
        trends = [(get_fit(tree, method), f'{label} ({get_fit(tree, method).exponent - 1:+.2f})'
                   .replace('-', '\u2212'), dashes)
                  for tree, method, label, dashes in TALK_PER_MASS_FITS]
    else:
        trends = [(get_fit(TALK_TREND['tree'], TALK_TREND['method']),
                   'wild-mammal trend', (3.7, 1.6))]
    from matplotlib.ticker import LogLocator, NullFormatter

    rc = {'font.size': 8, 'axes.labelsize': 9, 'xtick.labelsize': 7.5,
          'ytick.labelsize': 7.5, 'axes.edgecolor': TALK_MUTED,
          'xtick.color': TALK_MUTED, 'ytick.color': TALK_MUTED,
          'axes.labelcolor': TALK_TEXT, 'text.color': TALK_TEXT}
    with plt.rc_context(rc):
        fig, ax = plt.subplots(figsize=(size_in, size_in))
        ax.set_xscale('log')
        ax.set_yscale('log')
        ok = lambda d: d[(d[s.ADULT_MASS] > 0) & (d[s.YOUNG_MASS_RATE] > 0)]
        # y value: the rate, or the rate per gram of adult mass.
        yv = ((lambda d: d[s.YOUNG_MASS_RATE] / d[s.ADULT_MASS]) if per_mass
              else (lambda d: d[s.YOUNG_MASS_RATE]))
        wild = ok(mammals)
        # Reported litters/yr: grey circles. Estimated (365 / interval): grey
        # triangles, drawn on top so they aren't hidden in the cloud.
        calc = wild[s.LITTERS_PER_YEAR_SOURCE] == FROM_INTERVAL
        for sub, style in [(wild[~calc], TALK_REPORTED), (wild[calc], TALK_ESTIMATED)]:
            ax.scatter(sub[s.ADULT_MASS], yv(sub), rasterized=True, zorder=1, **style)

        xs = np.logspace(np.log10(wild[s.ADULT_MASS].min()),
                         np.log10(wild[s.ADULT_MASS].max()), 50)
        for fit, _, dashes in trends:
            ax.plot(xs, fit.prefactor * xs ** (fit.exponent - per_mass), color=TALK_TEXT,
                    lw=1, dashes=dashes, zorder=2)

        # Livestock litters/yr are all estimated (365 / parturition interval),
        # so triangles, scaled up like TALK_ESTIMATED.
        dom = ok(livestock)
        for name, groups, color in TALK_GROUPS:
            d = dom[dom[s.GROUP].isin(groups)]
            ax.scatter(d[s.ADULT_MASS], yv(d), marker='^', s=15, color=color,
                       edgecolor='w', linewidth=0.3, rasterized=True, zorder=3)

        # Direct labels, placed by hand around each cluster (data coordinates).
        if per_mass:
            label_at = {'cattle': (2.5e6, 0.05, 'left'),
                        'pigs': (2.2e5, 0.6, 'center'),
                        'sheep &\ngoats': (1.3e4, 0.02, 'right'),
                        'rabbits': (2.2e3, 2.2, 'right')}
        else:
            label_at = {'cattle': (3e6, 2.2e4, 'left'),
                        'pigs': (3.5e4, 6e4, 'right'),
                        'sheep &\ngoats': (1.3e4, 9e3, 'right'),
                        'rabbits': (1.5e3, 3e4, 'right')}
        for name, _, color in TALK_GROUPS:
            x, y, ha = label_at[name]
            ax.text(x, y, name, color=TALK_TEXT, ha=ha, va='center',
                    fontsize=8, fontweight='bold', linespacing=0.9)
        ax.text(3, 5e-3 if per_mass else 3e3, 'wild\nmammals', color=TALK_MUTED, fontsize=8,
                ha='left', va='center', linespacing=0.9)
        # Key for the trend line(s), in an empty corner.
        lines = [plt.Line2D([], [], color=TALK_TEXT, lw=1, dashes=dashes, label=label)
                 for _, label, dashes in trends]
        legend_style = dict(frameon=False, fontsize=6.5, handlelength=1.6 if not per_mass else 2.4,
                            handletextpad=0.5, labelspacing=0.3, labelcolor=TALK_MUTED,
                            borderaxespad=0.1)
        if per_mass:
            # Several trends: their own key, top right, above the livestock.
            ax.add_artist(ax.legend(handles=lines, loc='upper right', title='wild-mammal trend',
                                    title_fontsize=6.5, alignment='left', **legend_style))
            key = []
        else:
            key = lines
        key += [plt.Line2D([], [], ls='', marker=style['marker'],
                           markersize=3.5 * np.sqrt(style['s'] / 6),
                           color=style['color'], markeredgecolor='w',
                           markeredgewidth=0.3, label=label)
                for label, style in [('litters/yr reported', TALK_REPORTED),
                                     ('litters/yr estimated', TALK_ESTIMATED)]]
        ax.legend(handles=key, loc='lower left' if per_mass else 'lower right', **legend_style)

        for axis in (ax.xaxis, ax.yaxis):
            axis.set_major_locator(LogLocator(base=1000, numticks=10))
            axis.set_minor_locator(LogLocator(base=10, numticks=20))
            axis.set_minor_formatter(NullFormatter())
        ax.xaxis.set_major_formatter(_mass_formatter())
        mass_label = talk_mass_label(mammals, livestock)
        ax.set_xlim(1, 3e8)
        ax.set_xlabel(mass_label)
        if per_mass:
            ax.yaxis.set_major_locator(LogLocator(base=10, numticks=10))
            ax.yaxis.set_minor_locator(LogLocator(base=10, subs=np.arange(2, 10), numticks=20))
            ax.yaxis.set_major_formatter(_percent_formatter())
            ax.set_ylim(5e-4, 30)  # headroom: trend key above the rabbits
            ax.set_ylabel('offspring mass per year\n(% of ' + mass_label.replace(' body', '') + ')')
        else:
            ax.yaxis.set_major_formatter(_mass_formatter())
            ax.set_ylim(0.3, 3e6)
            ax.set_ylabel('offspring mass per year')
        ax.spines[['top', 'right']].set_visible(False)
        ax.tick_params(which='minor', length=2)
        fig.tight_layout(pad=0.3)
    return fig


# Genus deviation figure ---------------------------------------------------------

# Wild genera with fewer species than this aren't boxed (a box of 1-2 points is
# just a line); livestock species are always shown.
GENUS_MIN_SPECIES = 3


def _talk_trend(all_fits):
    """The talk figures' wild-mammal trend (TALK_TREND) of young mass rate."""
    f = all_fits[(all_fits.trait == s.YOUNG_MASS_RATE) & (all_fits.subset == TALK_TREND['subset'])
                 & (all_fits.tree == TALK_TREND['tree'])
                 & (all_fits.method == TALK_TREND['method'])]
    if len(f) != 1:
        raise KeyError(f'expected one {TALK_TREND} fit, found {len(f)}')
    return f.iloc[0]


def fold_from_trend(d, trend):
    """Young mass rate / the trend at the same adult mass. Dividing both by
    adult mass leaves this unchanged, so it is also the fold deviation of the
    mass-normalized rate from the mass-normalized trend."""
    return d[s.YOUNG_MASS_RATE] / (trend.prefactor * d[s.ADULT_MASS] ** trend.exponent)


def genus_deviation_groups(mammals, livestock, trend, min_species=GENUS_MIN_SPECIES):
    """Fold deviations grouped for the box plot, sorted by median (lowest first).

    Returns a list of dicts (label, fold, median_mass, color: None for wild,
    group: the livestock GROUP or None): wild genera with at least
    `min_species` species, and one group per livestock species in TALK_GROUPS'
    colours (breeds as points)."""
    ok = lambda d: d[(d[s.ADULT_MASS] > 0) & (d[s.YOUNG_MASS_RATE] > 0)]
    wild = ok(mammals).assign(fold=lambda d: fold_from_trend(d, trend))
    groups = [dict(label=genus, fold=d.fold.to_numpy(), median_mass=d[s.ADULT_MASS].median(),
                   color=None, group=None)
              for genus, d in wild.groupby('genus') if len(d) >= min_species]
    dom = ok(livestock).assign(fold=lambda d: fold_from_trend(d, trend))
    color = {g: c for _, gs, c in TALK_GROUPS for g in gs}
    names = {'Cattle': 'cattle', 'Pig': 'pigs', 'Sheep': 'sheep', 'Goat': 'goats',
             'Rabbit': 'rabbits'}
    groups += [dict(label=names.get(g, g.lower()), fold=d.fold.to_numpy(),
                    median_mass=d[s.ADULT_MASS].median(), color=color[g], group=g)
               for g, d in dom.groupby(s.GROUP)]
    return sorted(groups, key=lambda g: np.median(g['fold']))


def trend_band(phylo_boot, trend, mass, ci=95):
    """Percentile interval of the bootstrapped trend at `mass`, as a fold of the
    trend itself: (lo, hi). phylo_boot: draws with natural-log slope and
    intercept (results/phylo/boot_upham2019.csv)."""
    lm = np.log(np.asarray(mass, dtype=float))
    draws = np.exp(phylo_boot.intercept.to_numpy()[:, None]
                   + phylo_boot.slope.to_numpy()[:, None] * lm[None, :])
    fold = draws / (trend.prefactor * np.exp(trend.exponent * lm))[None, :]
    q = [(100 - ci) / 2, 100 - (100 - ci) / 2]
    return np.percentile(fold, q, axis=0)


def genus_deviation_talk_figure(mammals, livestock, fits, livestock_species,
                                all_fits=None, vetted=None, phylo_boot=None, ci=95,
                                size_in=(6.5, 2.6), min_species=GENUS_MIN_SPECIES):
    """Fold deviation from the wild-mammal trend (TALK_TREND) of young mass
    rate per unit adult mass, as box plots by genus (wild genera with at least
    `min_species` species) and by livestock species, sorted by median from
    furthest below the trend to furthest above. Styled like the talk figures.

    phylo_boot (bootstrap draws of the trend) adds a `ci`% band around 1x,
    evaluated at each group's median adult mass, so it steps from box to box.
    vetted adds the vetted commercial records as stars on their species' box."""
    if all_fits is None:
        raise ValueError('the genus deviation figure needs all_fits for its trend')
    from matplotlib.ticker import FixedLocator, NullFormatter
    from matplotlib.patches import Patch
    trend = _talk_trend(all_fits)
    groups = genus_deviation_groups(mammals, livestock, trend, min_species)

    rc = {'font.size': 8, 'axes.labelsize': 9, 'xtick.labelsize': 6.5,
          'ytick.labelsize': 7.5, 'axes.edgecolor': TALK_MUTED,
          'xtick.color': TALK_MUTED, 'ytick.color': TALK_MUTED,
          'axes.labelcolor': TALK_TEXT, 'text.color': TALK_TEXT}
    rng = np.random.default_rng(0)
    with plt.rc_context(rc):
        fig, ax = plt.subplots(figsize=size_in)
        ax.set_yscale('log')
        ax.axhline(1, color=TALK_TEXT, lw=1, dashes=(3.7, 1.6), zorder=1)
        key = []
        if phylo_boot is not None:
            lo, hi = trend_band(phylo_boot, trend, [g['median_mass'] for g in groups], ci)
            xs = np.arange(len(groups) + 1) - 0.5
            ax.fill_between(xs, np.append(lo, lo[-1]), np.append(hi, hi[-1]), step='post',
                            color='#d9d9d9', lw=0, zorder=0)
            key.append(Patch(color='#d9d9d9', label=f'trend, {ci}% bootstrap interval'))
        for i, g in enumerate(groups):
            label, fold, color = g['label'], g['fold'], g['color']
            edge = color or '#8c8c8c'
            ax.boxplot(fold, positions=[i], widths=0.6, whis=(0, 100), showfliers=False,
                       patch_artist=True, manage_ticks=False, zorder=2,
                       boxprops=dict(facecolor=color or '#e6e6e6', edgecolor=edge, lw=0.6,
                                     alpha=0.9 if color else 1),
                       medianprops=dict(color=TALK_TEXT if color else '#4d4d4d', lw=1),
                       whiskerprops=dict(color=edge, lw=0.6), capprops=dict(color=edge, lw=0.6))
            # Every species / breed as a point; whiskers span the full range.
            x = i + rng.uniform(-0.18, 0.18, len(fold))
            ax.scatter(x, fold, s=3 if color else 5, color=TALK_TEXT if color else '#6f6f6f',
                       edgecolor='none', alpha=0.5 if color else 0.8, zorder=3, rasterized=True)
        vetted_fold = []
        if vetted is not None:
            col = {g['group']: i for i, g in enumerate(groups) if g['group']}
            for species, d in vetted.groupby('species', sort=False):
                if species not in col:
                    continue
                i = col[species]
                f = fold_from_trend(d, trend).to_numpy()
                vetted_fold.append(f)
                color = groups[i]['color']
                ax.scatter(i + rng.uniform(-0.15, 0.15, len(f)), f, marker='*', s=80,
                           facecolor=color, edgecolor='w', linewidth=0.4, zorder=4)
            key.append(plt.Line2D([], [], ls='', marker='*', markersize=8, color=TALK_MUTED,
                                  markeredgecolor='w', markeredgewidth=0.4,
                                  label='vetted commercial records (US cows; DK, IE sows; FR does)'))
        if key:
            ax.legend(handles=key, loc='upper left', frameon=False, fontsize=6.5,
                      labelcolor=TALK_MUTED, handlelength=1.4, borderaxespad=0.2)
        ax.set_xticks(range(len(groups)))
        ax.set_xticklabels([g['label'] for g in groups], rotation=90)
        for tick, color in zip(ax.get_xticklabels(), [g['color'] for g in groups]):
            if color:
                tick.set_fontweight('bold')
                tick.set_color(TALK_TEXT)
                tick.set_fontsize(7.5)
            else:
                tick.set_fontstyle('italic')
        ax.set_xlim(-0.7, len(groups) - 0.3)
        ticks = [0.03, 0.1, 0.3, 1, 3, 10, 30]
        all_fold = [g['fold'] for g in groups] + vetted_fold
        lo = min(f.min() for f in all_fold)
        hi = max(f.max() for f in all_fold)
        ax.set_ylim(min(lo / 1.3, 0.3), max(hi * 1.3, 3))
        ax.yaxis.set_major_locator(FixedLocator(ticks))
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.set_yticklabels([f'{t:g}×' for t in ticks])
        ax.set_ylabel('offspring mass per year\nper kg, vs. wild trend')
        ax.text(-0.4, 1.08, 'wild-mammal trend', color=TALK_MUTED,
                fontsize=6.5, ha='left', va='bottom')
        ax.spines[['top', 'right']].set_visible(False)
        ax.tick_params(axis='x', length=0, pad=2)
        fig.tight_layout(pad=0.3)
    return fig


def genus_mass_groups(mammals, livestock, trait, min_species=GENUS_MIN_SPECIES):
    """Values of `trait` grouped for a box plot, sorted by the geometric mean
    adult (female) mass of each group, lightest first.

    Returns a list of dicts (label, values, gmean_mass, color: None for wild,
    group: the livestock GROUP or None): wild genera with at least
    `min_species` species that have both the trait and adult mass, and one
    group per livestock species in TALK_GROUPS' colours (breeds as points)."""
    ok = lambda d: d[(d[s.ADULT_MASS] > 0) & (d[trait] > 0)]
    gmean = lambda d: float(np.exp(np.log(d[s.ADULT_MASS]).mean()))
    groups = [dict(label=genus, values=d[trait].to_numpy(), gmean_mass=gmean(d),
                   color=None, group=None)
              for genus, d in ok(mammals).groupby('genus') if len(d) >= min_species]
    color = {g: c for _, gs, c in TALK_GROUPS for g in gs}
    names = {'Cattle': 'cattle', 'Pig': 'pigs', 'Sheep': 'sheep', 'Goat': 'goats',
             'Rabbit': 'rabbits'}
    groups += [dict(label=names.get(g, g.lower()), values=d[trait].to_numpy(),
                    gmean_mass=gmean(d), color=color[g], group=g)
               for g, d in ok(livestock).groupby(s.GROUP)]
    return sorted(groups, key=lambda g: g['gmean_mass'])


def genus_litter_size_talk_figure(mammals, livestock, fits, livestock_species,
                                  vetted=None, size_in=(10, 3),
                                  min_species=GENUS_MIN_SPECIES):
    """Litter size as box plots by genus (wild genera with at least
    `min_species` species) and by livestock species, ordered by the geometric
    mean adult female mass of the group, lightest left. Faint dividers mark
    where the ordering crosses each mass decade. Styled like the genus
    deviation talk figure; vetted adds the vetted records that report a
    litter size (the sows) as stars."""
    from matplotlib.ticker import FixedLocator, NullFormatter
    groups = genus_mass_groups(mammals, livestock, s.LITTER_SIZE, min_species)

    rc = {'font.size': 8, 'axes.labelsize': 9, 'xtick.labelsize': 5,
          'ytick.labelsize': 7.5, 'axes.edgecolor': TALK_MUTED,
          'xtick.color': TALK_MUTED, 'ytick.color': TALK_MUTED,
          'axes.labelcolor': TALK_TEXT, 'text.color': TALK_TEXT}
    rng = np.random.default_rng(0)
    with plt.rc_context(rc):
        fig, ax = plt.subplots(figsize=size_in)
        ax.set_yscale('log')
        # Mass decades: a divider before the first group at or above each.
        lm = np.log10([g['gmean_mass'] for g in groups])
        fmt = _mass_formatter()
        starts = {}  # first group at or above each decade; a later decade wins a tie
        for dec in range(int(np.ceil(lm.min())), int(np.floor(lm.max())) + 1):
            starts[int(np.searchsorted(lm, dec))] = dec
        for i, dec in starts.items():
            if 0 < i:
                ax.axvline(i - 0.5, color='#d9d9d9', lw=0.6, zorder=0)
            ax.text(i - 0.4, 1.0, f'≥ {fmt(10.0 ** dec, None)}', color=TALK_MUTED,
                    fontsize=6, ha='left', va='bottom', transform=ax.get_xaxis_transform())
        all_vals = []
        for i, g in enumerate(groups):
            vals, color = g['values'], g['color']
            all_vals.append(vals)
            edge = color or '#8c8c8c'
            ax.boxplot(vals, positions=[i], widths=0.6, whis=(0, 100), showfliers=False,
                       patch_artist=True, manage_ticks=False, zorder=2,
                       boxprops=dict(facecolor=color or '#e6e6e6', edgecolor=edge, lw=0.6,
                                     alpha=0.9 if color else 1),
                       medianprops=dict(color=TALK_TEXT if color else '#4d4d4d', lw=1),
                       whiskerprops=dict(color=edge, lw=0.6), capprops=dict(color=edge, lw=0.6))
            x = i + rng.uniform(-0.18, 0.18, len(vals))
            ax.scatter(x, vals, s=3 if color else 5, color=TALK_TEXT if color else '#6f6f6f',
                       edgecolor='none', alpha=0.5 if color else 0.8, zorder=3, rasterized=True)
        if vetted is not None:
            col = {g['group']: i for i, g in enumerate(groups) if g['group']}
            v = vetted[vetted[s.LITTER_SIZE] > 0]
            for species, d in v.groupby('species', sort=False):
                if species not in col:
                    continue
                i = col[species]
                f = d[s.LITTER_SIZE].to_numpy()
                all_vals.append(f)
                ax.scatter(i + rng.uniform(-0.15, 0.15, len(f)), f, marker='*', s=80,
                           facecolor=groups[i]['color'], edgecolor='w', linewidth=0.4,
                           zorder=4)
            if len(v):
                key = plt.Line2D([], [], ls='', marker='*', markersize=8, color=TALK_MUTED,
                                 markeredgecolor='w', markeredgewidth=0.4,
                                 label='vetted commercial records (DK, IE sows; FR does)')
                ax.legend(handles=[key], loc='upper left', bbox_to_anchor=(0, 0.93),
                          frameon=False, fontsize=6.5, labelcolor=TALK_MUTED,
                          handlelength=1.4, borderaxespad=0.2)
        ax.set_xticks(range(len(groups)))
        ax.set_xticklabels([g['label'] for g in groups], rotation=90)
        for tick, color in zip(ax.get_xticklabels(), [g['color'] for g in groups]):
            if color:
                tick.set_fontweight('bold')
                tick.set_color(TALK_TEXT)
                tick.set_fontsize(7)
            else:
                tick.set_fontstyle('italic')
        ax.set_xlim(-0.7, len(groups) - 0.3)
        hi = max(v.max() for v in all_vals)
        ax.set_ylim(0.75, hi * 1.25)
        ticks = [t for t in [1, 2, 4, 8, 16, 32] if t <= hi * 1.25]
        ax.yaxis.set_major_locator(FixedLocator(ticks))
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.set_yticklabels([f'{t:g}' for t in ticks])
        ax.set_ylabel('litter size\n(young per litter)')
        ax.spines[['top', 'right']].set_visible(False)
        ax.tick_params(axis='x', length=0, pad=2)
        fig.tight_layout(pad=0.3)
    return fig


def _gmean(x):
    return float(np.exp(np.log(np.asarray(x, dtype=float)).mean()))


def _gsd(x):
    """Geometric standard deviation (multiplicative; 1 = no spread)."""
    return float(np.exp(np.log(np.asarray(x, dtype=float)).std(ddof=1)))


def wild_scatter_gsd(mammals, trend):
    """Geometric SD of the wild species' fold deviations from `trend` (every
    species with adult mass and young mass rate): the typical multiplicative
    scatter of a wild mammal about the trend."""
    d = mammals[(mammals[s.ADULT_MASS] > 0) & (mammals[s.YOUNG_MASS_RATE] > 0)]
    return _gsd(fold_from_trend(d, trend))


def genus_litter_deviation_points(mammals, trend, min_species=GENUS_MIN_SPECIES):
    """Per wild genus (at least `min_species` species with adult mass, litter
    size and young mass rate): geometric mean litter size and geometric mean
    fold deviation from `trend`. Columns genus, n, litter_size, fold."""
    d = mammals[(mammals[s.ADULT_MASS] > 0) & (mammals[s.YOUNG_MASS_RATE] > 0)
                & (mammals[s.LITTER_SIZE] > 0)].assign(fold=lambda d: fold_from_trend(d, trend))
    out = d.groupby('genus').agg(n=('fold', 'size'),
                                 litter_size=(s.LITTER_SIZE, _gmean), fold=('fold', _gmean))
    return out[out.n >= min_species].reset_index()


def genus_litter_deviation_talk_figure(mammals, livestock, fits, livestock_species,
                                       all_fits=None, vetted=None, size_in=2.8,
                                       min_species=GENUS_MIN_SPECIES):
    """Fold deviation from the wild-mammal trend (TALK_TREND) against typical
    litter size, for slides. Wild genera (at least `min_species` species) are
    grey circles at their geometric means. Each livestock group (TALK_GROUPS'
    colours) is a large dot at the geometric mean over its FAO breeds, with
    bars spanning ×/÷ one geometric SD on each axis (the breeds are not drawn).
    vetted adds the vetted records that report a litter size (sows, does) as
    stars. A grey band spans x/÷ one geometric SD of the wild species about
    the trend. The legend is kept short; n, ρ and the bar definition go in the
    caption (docs/young_mass_rate_talk_caption.md)."""
    if all_fits is None:
        raise ValueError('the litter deviation figure needs all_fits for its trend')
    from matplotlib.ticker import FixedLocator, NullFormatter
    trend = _talk_trend(all_fits)
    wild = genus_litter_deviation_points(mammals, trend, min_species)
    dom = livestock[(livestock[s.ADULT_MASS] > 0) & (livestock[s.YOUNG_MASS_RATE] > 0)
                    & (livestock[s.LITTER_SIZE] > 0)]
    dom = dom.assign(fold=fold_from_trend(dom, trend))

    rc = {'font.size': 8, 'axes.labelsize': 9, 'xtick.labelsize': 7.5,
          'ytick.labelsize': 7.5, 'axes.edgecolor': TALK_MUTED,
          'xtick.color': TALK_MUTED, 'ytick.color': TALK_MUTED,
          'axes.labelcolor': TALK_TEXT, 'text.color': TALK_TEXT}
    with plt.rc_context(rc):
        fig, ax = plt.subplots(figsize=(size_in, size_in))
        ax.set_xscale('log')
        ax.set_yscale('log')
        ax.axhline(1, color=TALK_TEXT, lw=1, dashes=(3.7, 1.6), zorder=1)
        # Band: x/÷ one geometric SD of the wild species about the trend, the
        # same statistic as the livestock bars. (The trend's own bootstrap
        # interval is much narrower and depends on mass; it is in the caption.)
        g = wild_scatter_gsd(mammals, trend)
        ax.axhspan(1 / g, g, color='#ececec', lw=0, zorder=0)
        ax.scatter(wild.litter_size, wild.fold, s=14, color=TALK_WILD_COLOR, edgecolor='w',
                   linewidth=0.3, zorder=2)
        from matplotlib import patheffects
        halo = [patheffects.withStroke(linewidth=2, foreground='w')]
        # Label positions (data coordinates), clear of the bars and wild genera.
        label_at = {'cattle': (1.0, 2.5, 'center'), 'pigs': (9.8, 2.1, 'left'),
                    'sheep &\ngoats': (1.95, 1.85, 'left'), 'rabbits': (7.0, 10, 'right')}
        y_top = [wild.fold.max()]
        for name, gs, color in TALK_GROUPS:
            d = dom[dom[s.GROUP].isin(gs)]
            if d.empty:
                continue
            # Geometric mean, with bars spanning x/÷ one geometric SD across
            # breeds in each direction (the multiplicative spread).
            x, y = _gmean(d[s.LITTER_SIZE]), _gmean(d.fold)
            gx, gy = _gsd(d[s.LITTER_SIZE]), _gsd(d.fold)
            ax.errorbar([x], [y], xerr=[[x - x / gx], [x * gx - x]],
                        yerr=[[y - y / gy], [y * gy - y]], fmt='none', ecolor=color,
                        elinewidth=1.2, capsize=0, zorder=4)
            ax.scatter([x], [y], s=60, color=color, edgecolor='w', linewidth=0.8, zorder=5)
            y_top.append(y * gy)
            lx, ly, ha = label_at.get(name, (x * 1.1, y * 1.1, 'left'))
            ax.text(lx, ly, name, color=color, fontsize=8, linespacing=0.9,
                    fontweight='bold', ha=ha, va='center', zorder=6, path_effects=halo)
        if vetted is not None:
            v = vetted[vetted[s.LITTER_SIZE] > 0]
            color = {g: c for _, gs, c in TALK_GROUPS for g in gs}
            for species, d in v.groupby('species', sort=False):
                y_top.append(fold_from_trend(d, trend).max())
                ax.scatter(d[s.LITTER_SIZE], fold_from_trend(d, trend), marker='*', s=80,
                           facecolor=color.get(species, TALK_MUTED), edgecolor='w',
                           linewidth=0.4, zorder=6)
        from matplotlib.patches import Patch
        key = [Patch(color='#ececec', label='wild species, ×/÷ SD'),
               plt.Line2D([], [], ls='', marker='o', markersize=4, color=TALK_WILD_COLOR,
                          markeredgecolor='w', markeredgewidth=0.3,
                          label='wild genera'),
               ax.errorbar([np.nan], [np.nan], xerr=[[1], [1]], yerr=[[1], [1]], fmt='o',
                           ms=5, color=TALK_MUTED, mec='w', mew=0.6, elinewidth=1.2,
                           capsize=0, label='FAO breeds')]
        if vetted is not None and (vetted[s.LITTER_SIZE] > 0).any():
            key.append(plt.Line2D([], [], ls='', marker='*', markersize=8, color=TALK_MUTED,
                                  markeredgecolor='w', markeredgewidth=0.4,
                                  label='vetted records'))
        ax.legend(handles=key, loc='lower right', bbox_to_anchor=(1, 0.1), frameon=False,
                  fontsize=6, labelcolor=TALK_MUTED, handlelength=1, handletextpad=0.4,
                  borderaxespad=0.2)
        ax.set_ylim(top=max(y_top) * 1.3)
        xt = [1, 2, 4, 8, 16]
        ax.set_xlim(0.8, 22)
        ax.xaxis.set_major_locator(FixedLocator(xt))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_xticklabels([f'{t:g}' for t in xt])
        yt = [0.1, 0.3, 1, 3, 10]
        ax.yaxis.set_major_locator(FixedLocator(yt))
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.set_yticklabels([f'{t:g}×' for t in yt])
        ax.set_xlabel('offspring per birth')
        ax.set_ylabel('offspring mass per year\nper kg, vs. wild trend')
        ax.text(21, 0.92, 'wild-mammal trend', color=TALK_MUTED, fontsize=6.5,
                ha='right', va='top')
        ax.spines[['top', 'right']].set_visible(False)
        fig.tight_layout(pad=0.3)
    return fig
