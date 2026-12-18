import os

import pytest
import yaml

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def cfg():
    with open(os.path.join(REPO_DIR, 'config.yaml')) as fh:
        return yaml.safe_load(fh)
