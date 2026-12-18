#!/usr/bin/env python
"""Fit power laws of each trait vs. adult mass, with bootstrap intervals."""
import argparse

import pandas as pd

from _common import ensure_dir, load_config
from lifehist import fit


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config', default='config.yaml')
    ap.add_argument('--mammals', required=True)
    ap.add_argument('--livestock', required=True)
    ap.add_argument('--out', required=True, help='fits CSV')
    ap.add_argument('--table', required=True, help='markdown table')
    args = ap.parse_args()

    bcfg = load_config(args.config)['bootstrap']
    fits = fit.fit_all(pd.read_csv(args.mammals), pd.read_csv(args.livestock),
                       n_boot=bcfg['n_resamples'], ci=bcfg['ci'], seed=bcfg['seed'])
    for p in (args.out, args.table):
        ensure_dir(p)
    fits.to_csv(args.out, index=False)
    with open(args.table, 'w') as fh:
        fh.write(fit.fits_markdown(fits, bcfg['ci']))
    print(fits[fits.subset == 'combined'][['trait', 'exponent', 'exponent_lo', 'exponent_hi']]
          .to_string(index=False))


if __name__ == '__main__':
    main()
