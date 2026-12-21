#!/usr/bin/env python
"""Draw the fecundity figures."""
import argparse

import matplotlib
matplotlib.use('Agg')
import pandas as pd  # noqa: E402

from _common import ensure_dir, load_config  # noqa: E402
from lifehist import plot  # noqa: E402

FIGURES = {'calculation': plot.calculation_figure,
           'young_mass_rate': plot.young_mass_rate_figure,
           'litter_tradeoff': plot.litter_tradeoff_figure,
           'young_mass_rate_talk': plot.young_mass_rate_talk_figure,
           'young_mass_rate_per_mass_talk': plot.young_mass_rate_per_mass_talk_figure,
           'genus_deviation_talk': plot.genus_deviation_talk_figure,
           'genus_litter_size_talk': plot.genus_litter_size_talk_figure,
           'genus_litter_deviation_talk': plot.genus_litter_deviation_talk_figure}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('figure', choices=sorted(FIGURES))
    ap.add_argument('--config', default='config.yaml')
    ap.add_argument('--mammals', required=True)
    ap.add_argument('--livestock', required=True)
    ap.add_argument('--fits', required=True)
    ap.add_argument('--all-fits', help='tables/all_fits.csv: phylogenetic fits (calculation '
                                       'and talk figures)')
    ap.add_argument('--gleam', help='results/gleam.csv: GLEAM regional defaults '
                                    '(calculation figure)')
    ap.add_argument('--vetted', help='results/vetted_livestock.csv: vetted commercial '
                                     'records (calculation figure)')
    ap.add_argument('--phylo-boot', help='results/phylo/boot_upham2019.csv: bootstrap of the '
                                         'phylo. RMA trend (genus deviation figure)')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    cfg = load_config(args.config)
    kwargs = {}
    if args.figure in ('calculation', 'young_mass_rate_talk', 'young_mass_rate_per_mass_talk',
                       'genus_deviation_talk', 'genus_litter_deviation_talk') and args.all_fits:
        kwargs['all_fits'] = pd.read_csv(args.all_fits)
    if args.figure == 'calculation' and args.gleam:
        kwargs['gleam'] = pd.read_csv(args.gleam)
    if args.figure in ('calculation', 'genus_deviation_talk',
                       'genus_litter_size_talk', 'genus_litter_deviation_talk') and args.vetted:
        kwargs['vetted'] = pd.read_csv(args.vetted)
    if args.figure == 'genus_deviation_talk' and args.phylo_boot:
        kwargs['phylo_boot'] = pd.read_csv(args.phylo_boot)
        kwargs['ci'] = cfg['phylo_bootstrap']['ci']
    fig = FIGURES[args.figure](pd.read_csv(args.mammals), pd.read_csv(args.livestock),
                               pd.read_csv(args.fits), cfg['fao']['species'], **kwargs)
    ensure_dir(args.out)
    # No creation date in PDFs, so an unchanged figure gives an unchanged file.
    meta = {'CreationDate': None} if args.out.endswith('.pdf') else None
    fig.savefig(args.out, dpi=300, facecolor='w', metadata=meta)


if __name__ == '__main__':
    main()
