#!/usr/bin/env python
"""Extract GLEAM 2.0 regional cattle and pig herd parameters and compute their
young mass rates, for comparison with the livestock breed data."""
import argparse

from _common import ensure_dir, load_config  # noqa: E402
from lifehist import gleam  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config', default='config.yaml')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    cfg = load_config(args.config)
    params = gleam.read_gleam(cfg['raw']['gleam'])
    out = gleam.young_mass_rates(params, cfg['fao'].get('adult_mass', 'female'),
                                 cfg['gleam']['pig_litter_size'])
    ensure_dir(args.out)
    out.to_csv(args.out, index=False)
    print(f'{len(out)} GLEAM region/system rows -> {args.out}')


if __name__ == '__main__':
    main()
