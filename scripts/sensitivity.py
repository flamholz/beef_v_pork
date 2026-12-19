#!/usr/bin/env python
"""Compare livestock vs. wild-mammal trends with livestock mass as female vs. sex mean."""
import argparse

import pandas as pd

from _common import ensure_dir, load_config  # noqa: E402
from lifehist import sensitivity as sens  # noqa: E402
from lifehist.preprocess import read_fao  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config', default='config.yaml')
    ap.add_argument('--mammals', required=True)
    ap.add_argument('--fits', required=True)
    ap.add_argument('--all-fits', required=True)
    ap.add_argument('--out', required=True, help='CSV of per-species ratios')
    ap.add_argument('--table', required=True, help='markdown summary')
    args = ap.parse_args()

    cfg = load_config(args.config)
    fits, all_fits = pd.read_csv(args.fits), pd.read_csv(args.all_fits)
    ratios, odr = sens.compare(read_fao(cfg['raw']['fao']), cfg,
                               pd.read_csv(args.mammals), fits, all_fits)
    for p in (args.out, args.table):
        ensure_dir(p)
    ratios.to_csv(args.out, index=False)
    with open(args.table, 'w') as fh:
        fh.write(sens.markdown(ratios, odr, sens.wild_trends(fits, all_fits),
                               cfg['wild']['source']))
    print(f'livestock mass sensitivity -> {args.out}, {args.table}')


if __name__ == '__main__':
    main()
