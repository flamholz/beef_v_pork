#!/usr/bin/env python
"""Combine every power-law fit into one long-format CSV."""
import argparse

import pandas as pd

from _common import ensure_dir
from lifehist import summary


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--odr', required=True, help='results/fits.csv')
    ap.add_argument('--phylo', required=True, nargs='+', help='phylo_fit.R outputs')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    phylo = pd.concat([pd.read_csv(f) for f in args.phylo], ignore_index=True)
    out = summary.all_fits(pd.read_csv(args.odr), phylo)
    ensure_dir(args.out)
    out.to_csv(args.out, index=False, float_format='%.6g')
    print(f'{len(out)} fits -> {args.out}')


if __name__ == '__main__':
    main()
