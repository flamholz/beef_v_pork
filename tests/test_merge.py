"""Merging AnAge and PanTHERIA."""
import numpy as np
import pandas as pd
import pytest

from lifehist import filters, merge
from lifehist import schema as s


def wild(rows):
    """rows: (binomial, order, adult, neonate, litter, litters/yr, interval)"""
    df = pd.DataFrame(rows, columns=[s.ID, 'order'] + s.MEASURED)
    df['family'] = 'F'
    df['genus'] = df[s.ID].str.split().str[0]
    df['species'] = df[s.ID].str.split().str[1]
    df[s.GROUP] = s.WILD
    return df


ANAGE = wild([
    ['A both', 'Rodentia', 100, 4, 2, np.nan, 30],
    ['B anage', 'Rodentia', 50, 2, 3, 1, np.nan],
])
PANTHERIA = wild([
    ['A both', 'Rodentia-p', 400, np.nan, 8, 2, np.nan],
    ['C pan', 'Diprotodontia', 1000, 1, 1, 1, 365],
])


@pytest.fixture
def merged():
    return merge.merge_mammals(ANAGE, PANTHERIA).set_index(s.ID)


def test_union_of_species_and_source(merged):
    assert sorted(merged.index) == ['A both', 'B anage', 'C pan']
    assert merged.source.to_dict() == {'A both': 'both', 'B anage': 'anage', 'C pan': 'pantheria'}


def test_geometric_mean_when_both_have_a_value(merged):
    assert merged.loc['A both', s.ADULT_MASS] == pytest.approx(200)   # sqrt(100*400)
    assert merged.loc['A both', s.LITTER_SIZE] == pytest.approx(4)    # sqrt(2*8)


def test_value_from_one_database_is_kept(merged):
    # The old merge dropped PanTHERIA's value for species that are also in AnAge.
    assert merged.loc['A both', s.NEONATE_MASS] == 4                  # AnAge only
    assert merged.loc['A both', s.LITTERS_PER_YEAR_REPORTED] == 2     # PanTHERIA only
    assert merged.loc['A both', s.INTERBIRTH_INTERVAL] == 30
    assert merged.loc['C pan', s.ADULT_MASS] == 1000


def test_taxonomy_prefers_anage(merged):
    assert merged.loc['A both', 'order'] == 'Rodentia'
    assert merged.loc['C pan', 'order'] == 'Diprotodontia'


def test_keep_placental(merged):
    log = filters.FilterLog('m')
    out = merge.keep_placental(merged.reset_index(), log)
    assert 'C pan' not in out[s.ID].tolist()
    assert log.to_frame()[s.ID].tolist() == ['C pan']


def test_duplicate_names_rejected():
    with pytest.raises(ValueError, match='duplicate'):
        merge.merge_mammals(pd.concat([ANAGE, ANAGE]), PANTHERIA)


def test_geomean_of_available_ignores_nonpositive():
    a = pd.Series([4.0, np.nan, 0.0, np.nan])
    b = pd.Series([9.0, 5.0, 3.0, np.nan])
    out = merge.geomean_of_available(a, b)
    assert out[0] == pytest.approx(6)
    assert out[1] == 5 and out[2] == 3
    assert np.isnan(out[3])
