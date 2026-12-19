#!/usr/bin/env python
"""Download a raw dataset named in config.yaml (downloads:) and verify its checksum."""
import argparse

from _common import load_config  # noqa: E402
from lifehist.download import download  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dataset')
    ap.add_argument('--config', default='config.yaml')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    spec = load_config(args.config)['downloads'][args.dataset]
    download(spec['url'], args.out, spec['sha256'], spec.get('member'))
    print(f'{args.dataset}: {spec["url"]} -> {args.out} (sha256 ok)')


if __name__ == '__main__':
    main()
