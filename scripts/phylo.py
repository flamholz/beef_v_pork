#!/usr/bin/env python
"""Helpers for the phylogenetic fits: write the tip table, or the results table."""
import argparse

import pandas as pd

from _common import ensure_dir, load_config
from lifehist import phylo


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    t = sub.add_parser('tips', help='one row per tip, with taxonomy and traits')
    t.add_argument('--config', default='config.yaml')
    t.add_argument('--mammals', required=True)
    t.add_argument('--livestock', required=True)
    t.add_argument('--out', required=True)
    t.add_argument('--upham-out', help='also write tips matched to the Upham et al. 2019 tree')
    m = sub.add_parser('table', help='markdown table from phylo_fit.R output')
    m.add_argument('--fits', required=True, nargs='+')
    m.add_argument('--out', required=True)
    args = ap.parse_args()

    ensure_dir(args.out)
    if args.cmd == 'tips':
        cfg = load_config(args.config)
        tips = phylo.tip_table(pd.read_csv(args.mammals), pd.read_csv(args.livestock),
                               cfg['fao_taxonomy'])
        tips.to_csv(args.out, index=False)
        if args.upham_out:
            upham = pd.read_csv(cfg['upham2019']['taxonomy'])
            matched, unmatched = phylo.match_upham(tips, upham)
            ensure_dir(args.upham_out)
            matched.to_csv(args.upham_out, index=False)
            merged = matched.tip.str.contains(' / ').sum()
            print(f'Upham tree: {len(matched)} tips matched ({merged} merged from two names), '
                  f'{len(unmatched)} not found')
    else:
        fits = pd.concat([pd.read_csv(f) for f in args.fits], ignore_index=True)
        fits = fits.sort_values(['trait', 'subset', 'tree'], kind='stable',
                                key=lambda c: c.map({t: i for i, t in enumerate(phylo.FIT_TRAITS)})
                                if c.name == 'trait' else c)
        with open(args.out, 'w') as fh:
            fh.write(phylo.phylo_markdown(fits))


if __name__ == '__main__':
    main()
