#!/usr/bin/env python
"""Convert the vetted commercial livestock records (data/vetted_livestock.csv)
to the pipeline's units and compute their young mass rates."""
import argparse

import pandas as pd

from _common import ensure_dir, load_config  # noqa: E402
from lifehist import vetted  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config', default='config.yaml')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    cfg = load_config(args.config)
    records = pd.read_csv(cfg['raw']['vetted'], keep_default_na=False)
    sources = pd.read_csv(cfg['raw']['vetted_sources'], keep_default_na=False)
    unknown = set(records.source_id) - set(sources.source_id)
    if unknown:
        raise SystemExit(f'sources not in {cfg["raw"]["vetted_sources"]}: {sorted(unknown)}')
    out = vetted.young_mass_rates(records)
    ensure_dir(args.out)
    out.to_csv(args.out, index=False)
    print(f'{len(out)} vetted records -> {args.out}')


if __name__ == '__main__':
    main()
