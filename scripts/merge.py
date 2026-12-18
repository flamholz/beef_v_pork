#!/usr/bin/env python
"""Merge cleaned AnAge and PanTHERIA tables and keep placental mammals."""
import argparse

import pandas as pd

from _common import ensure_dir
from lifehist import filters, merge


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--anage', required=True)
    ap.add_argument('--pantheria', required=True)
    ap.add_argument('--upham-taxonomy', help='standardize names to Upham et al. 2019 first')
    ap.add_argument('--out', required=True)
    ap.add_argument('--log', required=True, help='filter log CSV')
    args = ap.parse_args()

    upham = pd.read_csv(args.upham_taxonomy) if args.upham_taxonomy else None
    merged = merge.merge_mammals(pd.read_csv(args.anage), pd.read_csv(args.pantheria), upham)
    log = filters.FilterLog('merged_mammals')
    merged = merge.keep_placental(merged, log)
    for p in (args.out, args.log):
        ensure_dir(p)
    merged.to_csv(args.out, index=False)
    log.to_frame().to_csv(args.log, index=False)
    print(f'merged: {len(merged)} placental species; source counts '
          f'{merged.source.value_counts().to_dict()}')
    if upham is not None:
        renamed = ((merged.anage_name.notna() & (merged.anage_name != merged[merge.s.ID]))
                   | (merged.pantheria_name.notna() & (merged.pantheria_name != merged[merge.s.ID])))
        print(f'  {renamed.sum()} species renamed to Upham et al. 2019 names')


if __name__ == '__main__':
    main()
