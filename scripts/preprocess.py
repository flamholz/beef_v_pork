#!/usr/bin/env python
"""Preprocess and filter one raw database into the shared column format."""
import argparse

from _common import ensure_dir, load_config
from lifehist import preprocess as pp

READERS = {'ernest': (pp.read_ernest, pp.preprocess_ernest),
           'anage': (pp.read_anage, pp.preprocess_anage),
           'pantheria': (pp.read_pantheria, pp.preprocess_pantheria),
           'fao': (pp.read_fao, pp.preprocess_fao)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dataset', choices=sorted(READERS))
    ap.add_argument('--config', default='config.yaml')
    ap.add_argument('--out', required=True, help='cleaned CSV')
    ap.add_argument('--log', required=True, help='filter log CSV')
    args = ap.parse_args()

    cfg = load_config(args.config)
    read, process = READERS[args.dataset]
    clean, log = process(read(cfg['raw'][args.dataset]), cfg)
    for p in (args.out, args.log):
        ensure_dir(p)
    clean.to_csv(args.out, index=False)
    log.to_frame().to_csv(args.log, index=False)
    print(f'{args.dataset}: {len(clean)} records, {len(log)} values/rows filtered')


if __name__ == '__main__':
    main()
