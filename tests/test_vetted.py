"""Vetted commercial livestock records: unit conversion and young mass rates."""
import pandas as pd
import pytest

from lifehist import schema as s
from lifehist import vetted


def rec(record_id, species, trait, value, unit, source='src'):
    return dict(record_id=record_id, species=species, breed_group='b', cross_type='c',
                population='p', country='x', trait=trait, value=value, unit=unit,
                source_id=source)


def records():
    return pd.DataFrame([
        rec('cow', 'Cattle', 'female_mass', 1000, 'lb'),
        rec('cow', 'Cattle', 'calves_born_per_cow_per_yr', 90, '% of cows alive at calving'),
        rec('cow', 'Cattle', 'birth_mass', 90, 'lb (steer basis)'),
        rec('cow', 'Cattle', 'birth_mass_heifer_adjustment', 6, 'lb', source='other'),
        rec('sow', 'Pig', 'litters_per_sow_per_yr', 2.5, 'litters/sow/yr'),
        rec('sow', 'Pig', 'born_alive_per_litter', 10, 'piglets/litter'),
        rec('sow', 'Pig', 'female_mass', 200, 'kg'),
        rec('sow', 'Pig', 'birth_mass', 1200, 'g'),
    ])


def test_rates():
    d = vetted.young_mass_rates(records()).set_index('record_id')
    assert list(d.index) == ['cow', 'sow']
    cow, sow = d.loc['cow'], d.loc['sow']
    assert cow[s.ADULT_MASS] == pytest.approx(1000 * vetted.LB_G)
    # Steer-basis birth weight minus half the heifer adjustment: sex mean.
    assert cow[s.NEONATE_MASS] == pytest.approx(87 * vetted.LB_G)
    assert cow[s.YOUNG_PER_YEAR] == pytest.approx(0.9)
    assert cow[s.YOUNG_MASS_RATE] == pytest.approx(0.9 * 87 * vetted.LB_G)
    assert pd.isna(cow[s.LITTER_SIZE])
    assert cow.sources == 'src;other'
    assert sow[s.ADULT_MASS] == 200_000
    assert sow[s.YOUNG_PER_YEAR] == pytest.approx(25)
    assert sow[s.YOUNG_MASS_RATE] == pytest.approx(25 * 1200)


def test_rabbit_litters_from_produced_ratio():
    r = pd.DataFrame([
        rec('doe', 'Rabbit', 'female_mass', 4.5, 'kg'),
        rec('doe', 'Rabbit', 'birth_mass', 60, 'g'),
        rec('doe', 'Rabbit', 'born_alive_per_litter', 9.9, 'kits/litter'),
        rec('doe', 'Rabbit', 'young_produced_per_doe_per_yr', 54.6, 'rabbits/doe/yr'),
        rec('doe', 'Rabbit', 'young_produced_per_litter', 8.0, 'rabbits/litter'),
    ])
    doe = vetted.young_mass_rates(r).set_index('record_id').loc['doe']
    assert doe[s.LITTERS_PER_YEAR] == pytest.approx(54.6 / 8.0)
    assert doe[s.YOUNG_PER_YEAR] == pytest.approx(9.9 * 54.6 / 8.0)
    assert doe[s.YOUNG_MASS_RATE] == pytest.approx(60 * 9.9 * 54.6 / 8.0)


def test_missing_trait_rejected():
    r = records()
    with pytest.raises(ValueError, match="sow: missing \\['born_alive_per_litter'\\]"):
        vetted.young_mass_rates(r[r.trait != 'born_alive_per_litter'])


def test_bad_unit_and_duplicates_rejected():
    r = records()
    r.loc[r.trait == 'female_mass', 'unit'] = 'stone'
    with pytest.raises(ValueError, match='unknown mass unit'):
        vetted.young_mass_rates(r)
    with pytest.raises(ValueError, match='repeated traits'):
        vetted.young_mass_rates(pd.concat([records(), records().iloc[:1]]))
