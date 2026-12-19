"""Shared column names."""

# Identifies a record: binomial name for wild mammals, "species|country|breed" for FAO.
ID = 'record_id'
GROUP = 'group'  # 'Wild mammals' or the livestock species name

# Taxonomy (wild mammals).
TAXONOMY = ['order', 'family', 'genus', 'species']

# Measured traits, all per-species (wild) or per-breed (livestock) averages.
ADULT_MASS = 'adult_mass_g'
NEONATE_MASS = 'neonate_mass_g'
LITTER_SIZE = 'litter_size'
LITTERS_PER_YEAR_REPORTED = 'litters_per_year_reported'
INTERBIRTH_INTERVAL = 'interbirth_interval_d'

MEASURED = [ADULT_MASS, NEONATE_MASS, LITTER_SIZE,
            LITTERS_PER_YEAR_REPORTED, INTERBIRTH_INTERVAL]

# Derived traits (see derive.py).
LITTERS_PER_YEAR = 'litters_per_year'
YOUNG_PER_YEAR = 'young_per_year'
YOUNG_MASS_RATE = 'young_mass_rate_g_per_yr'

DERIVED = [LITTERS_PER_YEAR, YOUNG_PER_YEAR, YOUNG_MASS_RATE]

# Where litters per year came from: 'reported', or 'interval' (365 / interval).
LITTERS_PER_YEAR_SOURCE = 'litters_per_year_source'

WILD = 'Wild mammals'
