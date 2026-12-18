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
    m = sub.add_parser('table', help='markdown table from phylo_fit.R output')
    m.add_argument('--fits', required=True)
    m.add_argument('--out', required=True)
    args = ap.parse_args()

    ensure_dir(args.out)
    if args.cmd == 'tips':
        cfg = load_config(args.config)
        tips = phylo.tip_table(pd.read_csv(args.mammals), pd.read_csv(args.livestock),
                               cfg['fao_taxonomy'])
        tips.to_csv(args.out, index=False)
    else:
        with open(args.out, 'w') as fh:
            fh.write(phylo.phylo_markdown(pd.read_csv(args.fits)))


if __name__ == '__main__':
    main()
