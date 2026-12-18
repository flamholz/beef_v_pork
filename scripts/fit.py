#!/usr/bin/env python
"""Fit power laws of each trait vs. adult mass."""
import argparse

import pandas as pd

from _common import ensure_dir
from lifehist import fit


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--mammals', required=True)
    ap.add_argument('--livestock', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    fits = fit.fit_all(pd.read_csv(args.mammals), pd.read_csv(args.livestock))
    ensure_dir(args.out)
    fits.to_csv(args.out, index=False)
    print(fits[fits.subset == 'combined'].to_string(index=False))


if __name__ == '__main__':
    main()
