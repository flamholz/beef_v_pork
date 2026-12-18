"""Shared setup for the pipeline scripts: import path and config loading."""
import os
import sys

import yaml

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_DIR, 'src'))


def load_config(path):
    with open(path) as fh:
        return yaml.safe_load(fh)


def ensure_dir(path):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
