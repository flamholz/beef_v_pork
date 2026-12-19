#!/usr/bin/env python
"""Build the wild-mammal table and keep placental mammals: either merge cleaned
AnAge and PanTHERIA tables (--anage, --pantheria), or use one cleaned database
on its own (--single NAME=PATH, e.g. ernest=results/clean/ernest.csv)."""
import argparse

import pandas as pd

from _common import ensure_dir
from lifehist import filters, merge


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--anage')
    ap.add_argument('--pantheria')
    ap.add_argument('--single', help='NAME=PATH of one cleaned database, used alone')
    ap.add_argument('--upham-taxonomy', help='standardize names to Upham et al. 2019 first')
    ap.add_argument('--out', required=True)
    ap.add_argument('--log', required=True, help='filter log CSV')
    args = ap.parse_args()
    if bool(args.single) == bool(args.anage or args.pantheria):
        ap.error('give either --single or both --anage and --pantheria')

    upham = pd.read_csv(args.upham_taxonomy) if args.upham_taxonomy else None
    if args.single:
        name, path = args.single.split('=', 1)
        mammals = merge.single_source_mammals(pd.read_csv(path), name, upham)
        log = filters.FilterLog(f'{name}_mammals')
        name_cols = [f'{name}_name']
    else:
        mammals = merge.merge_mammals(pd.read_csv(args.anage), pd.read_csv(args.pantheria), upham)
        log = filters.FilterLog('merged_mammals')
        name_cols = ['anage_name', 'pantheria_name']
    mammals = merge.keep_placental(mammals, log)
    for p in (args.out, args.log):
        ensure_dir(p)
    mammals.to_csv(args.out, index=False)
    log.to_frame().to_csv(args.log, index=False)
    print(f'wild mammals: {len(mammals)} placental species; source counts '
          f'{mammals.source.value_counts().to_dict()}')
    if upham is not None:
        ids = mammals[merge.s.ID]
        renamed = pd.concat([mammals[c].notna() & (mammals[c] != ids) for c in name_cols],
                            axis=1).any(axis=1)
        print(f'  {renamed.sum()} species renamed to Upham et al. 2019 names')


if __name__ == '__main__':
    main()
