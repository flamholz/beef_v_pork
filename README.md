# beef_v_pork
collaboration with gidi

## Fecundity pipeline

Computes young mass production rate (neonate mass × litter size × litters/yr)
vs. adult body mass for wild placental mammals (Ernest 2003, female masses;
AnAge + PanTHERIA optional via `wild.source`) and livestock (FAO DAD-IS:
cattle, pigs, goats, sheep; female mass).

    snakemake -c1                  # build everything in results/ and figures/fecundity_*.png
    pytest tests -m "not outputs"  # unit tests only

- `config.yaml`: input files, filter thresholds (with references), livestock species
- `src/lifehist/`: preprocessing, filters, merge, derived traits, fits, plots
- `results/filter_log/*.csv`: every value or row removed by a filter, and why
- `results/fits.csv`: power-law fits for wild, livestock and combined data
