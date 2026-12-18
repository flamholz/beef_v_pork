#!/usr/bin/env python
"""Add derived fecundity traits (litters/yr, young/yr, young mass rate)."""
import argparse

import pandas as pd

from _common import ensure_dir, load_config
from lifehist import derive


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config', default='config.yaml')
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    cfg = load_config(args.config)
    df = derive.add_derived(pd.read_csv(args.inp), cfg['days_per_year'])
    ensure_dir(args.out)
    df.to_csv(args.out, index=False)


if __name__ == '__main__':
    main()
