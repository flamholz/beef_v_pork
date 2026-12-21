"""Values hard-coded in config.yaml agree with the raw data they were taken from."""
import os

import numpy as np
import pandas as pd
import pytest

from conftest import REPO_DIR

BINOMIAL = {'Cattle': 'Bos taurus', 'Sheep': 'Ovis aries',
            'Goat': 'Capra hircus', 'Pig': 'Sus scrofa', 'Rabbit': 'Oryctolagus cuniculus'}


def test_gestation_matches_anage_and_pantheria(cfg):
    for db in ('anage', 'pantheria'):
        if not os.path.exists(os.path.join(REPO_DIR, cfg['raw'][db])):
            pytest.skip(f'{cfg["raw"][db]} not downloaded yet (run snakemake)')
    anage = pd.read_csv(os.path.join(REPO_DIR, cfg['raw']['anage']), sep='\t')
    anage['binomial'] = anage.Genus.str.strip() + ' ' + anage.Species.str.strip()
    anage = anage.set_index('binomial')['Gestation/Incubation (days)']
    pan = pd.read_csv(os.path.join(REPO_DIR, cfg['raw']['pantheria']), sep='\t',
                      na_values=[-999]).set_index('MSW05_Binomial')['9-1_GestationLen_d']
    assert set(cfg['fao_gestation_d']) == set(cfg['fao']['species'])
    for species, gestation in cfg['fao_gestation_d'].items():
        b = BINOMIAL[species]
        assert gestation == pytest.approx(np.sqrt(anage[b] * pan[b]), abs=0.1), species
