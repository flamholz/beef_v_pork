#!/usr/bin/env python
"""Export filtered livestock breeds, grouped by taxonomy and ranked by young
mass rate relative to the wild-mammal trend. Derived values are
written to 2 significant figures; measured values are left as reported."""
import argparse

import pandas as pd

from _common import ensure_dir, load_config  # noqa: E402
from lifehist.livestock_export import derived_cols, rank_breeds, round_sig  # noqa: E402
from lifehist.sensitivity import wild_trends  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config', default='config.yaml')
    ap.add_argument('--livestock', required=True)
    ap.add_argument('--fits', required=True)
    ap.add_argument('--all-fits', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    cfg = load_config(args.config)
    trends = wild_trends(pd.read_csv(args.fits), pd.read_csv(args.all_fits))
    out = rank_breeds(pd.read_csv(args.livestock), cfg['fao_taxonomy'], trends,
                      qc=cfg.get('qc_flags'))
    ensure_dir(args.out)
    round_sig(out, derived_cols(out)).to_csv(args.out, index=False)
    print(f'{len(out)} livestock breeds -> {args.out}')


if __name__ == '__main__':
    main()
