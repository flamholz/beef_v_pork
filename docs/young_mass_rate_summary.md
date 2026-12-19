# Young mass production rate vs. adult body mass

How much offspring mass does a mammal produce per year, and how does that scale with adult body mass? This note summarizes the results of the Snakemake pipeline in this repository (`snakemake -c1`). The numbers come from `tables/all_fits.csv`, `tables/power_law_fits.md`, `tables/phylo_fits.md`, `tables/livestock_mass_sensitivity.md` and `results/gleam.csv`; rerun the pipeline to update them.

## Summary

- **Young mass rate scales as roughly M^0.73–0.77 with adult body mass M**, and the relationship is tight: R = 0.94–0.96 across eight orders of magnitude in mass.
- **Production per unit body mass falls with size.** By the wild-mammal fit, a 20 g mammal produces about half its own mass in young per year (house mice: about 1.8×), and a 500 kg mammal about 3%.
- **The scaling comes almost entirely from neonate mass (∝ M^0.91–0.94),** reduced slightly because larger mammals produce fewer young per year (∝ M^−0.19 in wild mammals).
- **Of the livestock, only pigs clearly out-produce wild mammals of the same size.** Against the ordinary fit, cattle, sheep and goats are 1.5–1.6× above the wild trend and pigs 4×. Against the steeper phylogenetic fit, cattle fall slightly below the wild trend (0.8×), sheep and goats sit on it (1.0–1.1×), and pigs remain well above it (2.6×).
- **FAO GLEAM regional defaults give the same picture independently of the breed data.** GLEAM cattle sit at 0.7–1.0× the phylogenetic trend, and pigs above it (about 1.5–2.5× for 10–12 piglets per litter).
- **A small vetted set of commercial beef cattle and pigs points the same way.** Cows from USDA breed evaluations sit at 1.1–1.3× the phylogenetic trend, and Danish and Irish sows at 3.3–3.6×. These figures use female weight only.
- **Accounting for relatedness widens the plausible range of the exponent to about 0.62–0.85,** depending on the fitting method. The species are not independent data points (Pagel's λ ≈ 0.86–0.96).

## Data and calculation

Young mass rate (g/yr) = neonate mass × litter size × litters per year.

| Source | Unit | N with young mass rate | Adult mass range |
|---|---|---|---|
| AnAge + PanTHERIA, merged | wild placental species | 841 (20 orders) | 2 g – 145 t |
| FAO DAD-IS | livestock breeds | 364 (108 cattle, 64 goat, 51 pig, 141 sheep); 348 also have adult mass | 15 kg – 1,170 kg |
| FAO GLEAM 2.0 (reference only, not fitted) | region × production system | 47 (19 cattle, 28 pig) | 68 kg – 822 kg |
| Vetted commercial records (reference only, not fitted) | breed group or national herd | 14 (12 beef cattle, 2 pig) | 238 kg – 616 kg (female) |

- **Litters per year.** For wild mammals, the reported value is used when available (751 species). Otherwise it is 365 / interbirth interval (90 species). These are marked in the figures: open circles, or triangles in the presentation figure. The interval-based value overestimates for seasonal breeders. For livestock it is always 365 / parturition interval.
- **Adult mass.** Wild-mammal masses are one value per species that doesn't distinguish the sexes. PanTHERIA standardizes its values to both sexes; AnAge doesn't say. Livestock adult mass is therefore the mean of the male and female weights where both are reported (`fao.adult_mass: sex_mean`), so both groups are on the same basis.
- **All AnAge mammals are used.** AnAge's "Data quality" column rates only the maximum-longevity record, so it is not used as a filter. An earlier version of the pipeline dropped AnAge species rated "low" or "questionable"; including them adds 15 species and changes no wild-mammal exponent by more than 0.005. The exception is the phylogenetic RMA slope of litter size, which has no meaning because the underlying correlation is about zero.
- **Implausible values are removed by filters**, each logged in `results/filter_log/`. Examples: intervals shorter than pregnancy length + 15 days, and neonates of at least 1/3 of the adult's mass in livestock. All thresholds are in `config.yaml`.

## Main fit

Orthogonal distance regression (ODR) on log–log data, with 95% bootstrap intervals (1,000 resamples):

| Data | N | Exponent b | Prefactor a (g/yr at 1 g) | R | Typical fold error |
|---|---:|---|---|---:|---:|
| Wild mammals | 841 | 0.730 [0.713, 0.745] | 1.03 [0.90, 1.18] | 0.94 | 2.5 |
| Livestock breeds | 348 | 0.765 [0.732, 0.799] | 1.20 [0.80, 1.78] | 0.89 | 1.5 |
| Combined | 1,189 | 0.773 [0.761, 0.786] | 0.84 [0.74, 0.96] | 0.96 | 2.3 |

The livestock-only fit spans little more than one order of magnitude in mass, so on its own it constrains the exponent poorly. The combined fit is pulled toward livestock, because each of the ~340 breeds counts as a separate data point.

## Where the exponent comes from

Because the factors multiply, their exponents roughly add:

| Factor (wild mammals) | Exponent | R |
|---|---|---:|
| Neonate mass | 0.910 [0.897, 0.923] | 0.97 |
| × Litter size | −0.059 [−0.066, −0.052] | −0.29 |
| × Litters per year | −0.107 [−0.117, −0.097] | −0.49 |
| = Young per year | −0.185 [−0.202, −0.168] | −0.49 |
| **Young mass rate (sum ≈ 0.73)** | **0.730 [0.713, 0.745]** | 0.94 |

The sums don't add exactly, because each factor is fitted on the species that have that trait.

Neonate mass does almost all the work. Litter size and litters per year each decline weakly with mass, and they do not compensate for each other: the two are *positively* correlated (r = +0.48; +0.40 after removing the effect of body mass). Species with many litters also tend to have large litters. See `figures/fecundity_calculation.png` and `figures/fecundity_litter_tradeoff.png`.

## Livestock compared with wild mammals

Each species' median breed is compared with two wild-mammal trends at the same adult mass. One is the ODR fit above (exponent 0.73). The other is the phylogenetic RMA fit to wild species on the Upham tree (exponent 0.85; see below), which is the trend line in the presentation figure.

| Species | Median adult mass | Median young mass rate | ODR prediction | Ratio | Ratio, phylogenetic RMA |
|---|---:|---:|---:|---:|---:|
| Cattle | 730 kg | 29 kg/yr | 20 kg/yr | 1.5 | 0.78 |
| Sheep | 67 kg | 5.4 kg/yr | 3.4 kg/yr | 1.6 | 1.09 |
| Goat | 62 kg | 4.7 kg/yr | 3.2 kg/yr | 1.5 | 1.01 |
| Pig | 119 kg | 21 kg/yr | 5.2 kg/yr | 4.0 | 2.56 |

Against the ODR fit, the ruminants sit within the typical 2.5-fold scatter of wild mammals, though consistently above it. Against the steeper phylogenetic trend, they match the wild-mammal expectation, or for cattle fall slightly below it. Pigs are well above either trend, because of large litters (median 8.5) and more than two litters a year. Relative to her own mass (mean-of-sexes basis), a sow produces about 14% of her body mass in young per year; for cattle the figure is 4%.

### Independent check: FAO GLEAM regional defaults

DAD-IS breed records are entered by national coordinators and are not vetted centrally. A check of the top-ranked breeds found many implausible values (`docs/livestock_top_breeds_verification.md`). As an independent reference, the pipeline also reads the default herd parameters of FAO's Global Livestock Environmental Assessment Model (GLEAM 2.0, Supplement S1). These are compiled per region and production system from literature, surveys and expert judgment:

- dairy and beef cattle in 10 world regions;
- pigs in backyard, intermediate and industrial systems.

Young mass rate is computed the same way, from GLEAM's adult weights (mean of sexes), offspring birth weight and parturitions per year:

- **Cattle:** one calf per calving, at GLEAM's calving rate.
- **Pigs:** GLEAM's published tables give no litter size, so each pig system is drawn as a range over 6–14 piglets per litter (config `gleam.pig_litter_size`).

GLEAM points are drawn on panel E of `figures/fecundity_calculation.png` and are not used in any fit.

| GLEAM | Regions | Adult mass | Ratio, phylogenetic RMA (median) | Ratio, ODR (median) |
|---|---:|---|---|---|
| Dairy cattle | 10 | 308–822 kg | 0.68–0.93 (0.83) | 1.19–1.78 (1.58) |
| Beef cattle | 9 | 296–744 kg | 0.70–1.01 (0.90) | 1.21–1.90 (1.64) |
| Backyard pigs | 9 | 68–134 kg | 1.2–2.9 at 6–14 piglets | 1.9–4.5 at 6–14 piglets |
| Intermediate pigs | 9 | 185–245 kg | 0.9–2.1 at 6–14 piglets | 1.5–3.5 at 6–14 piglets |
| Industrial pigs | 10 | 185–245 kg | 1.2–2.7 at 6–14 piglets | 2.0–4.6 at 6–14 piglets |

The pig ranges are the medians over regions at 6 and 14 piglets per litter.

- **Cattle:** GLEAM agrees with the DAD-IS breeds. Cattle sit on or slightly below the phylogenetic trend (DAD-IS median 0.78).
- **Pigs:** with 10–12 piglets per litter, GLEAM pigs come out at 1.5–2.5× the phylogenetic trend. That is lower than the DAD-IS median (2.56) but still clearly above the wild-mammal expectation, and even at only 6 piglets per litter they are near or above it (medians 0.9–1.2).

### Independent check: vetted commercial beef cattle and pigs

To test the livestock result on measured data, `data/vetted_livestock.csv` holds a small hand-assembled set of commercial records from developed countries. It favours beef cattle, since the question is meat production. Each source value is one row, in the units the source reports, with its table or section; citations are in `data/vetted_livestock_sources.csv`. The `vetted` rule converts the values to the pipeline's units (`results/vetted_livestock.csv`). The records are drawn as stars on panel E of `figures/fecundity_calculation.png` and are not used in any fit.

- **Beef cattle, USDA Meat Animal Research Center breed evaluations.** Each row is one group of first-cross cows (sire breed × Hereford, Angus or composite dams), with cow weight, calving rate and calf birth weight measured on the same cows.
  - 1990s cows (Cycle V): mature weight from the fitted growth curve (Freetly, Kuehn & Cundiff 2011, *J. Anim. Sci.* 89:2373). Calf crop born and birth weight at ages 3–7, 1995–99 (Germplasm Evaluation Progress Report No. 19, Table 9). Hereford, Angus, Brahman, Boran, Tuli and Belgian Blue sires.
  - 1970s cows (Cycle I): weight at 7.5 years, and calf crop born and birth weight at ages 4–8 (Progress Report No. 9, Tables 5 and 6). Hereford × Angus, Jersey, South Devon, Limousin, Simmental and Charolais sires.
- **Pigs: national herd reproduction combined with sow and piglet weights from studies in the same country.** Litters per sow per year and piglets born alive per litter are 2025 national figures presented at InterPIG (reported by Teagasc).
  - Denmark: sow weight 2 days after farrowing (multiparous DanBred sows, Pedersen et al. 2019); piglet birth weight from 12 commercial herds (Riddersholm et al. 2021).
  - Ireland: sow weight at weaning and piglet birth weight from the untreated control group of a Teagasc Moorepark trial (Arnaud et al. 2023).

| Vetted records | N | Female mass | Ratio, phylogenetic RMA (median) | Ratio, ODR (median) |
|---|---|---|---|---|
| Beef cows, 1990s (USDA MARC Cycle V) | 6 | 515–598 kg | 1.13–1.28 (1.24) | 2.11–2.38 (2.31) |
| Beef cows, 1970s (USDA MARC Cycle I) | 6 | 485–616 kg | 1.22–1.28 (1.26) | 2.29–2.39 (2.36) |
| Danish sows (DanBred) | 1 | 238 kg | 3.61 | 6.10 |
| Irish sows (Large White × Landrace) | 1 | 242 kg | 3.31 | 5.60 |

What the vetted set shows:

- **Beef cattle:** the cows sit slightly above the phylogenetic trend, the same at 1970s and 1990s genetics. That is a little higher than GLEAM beef cattle (median 0.90) and the DAD-IS cattle (0.78), partly because adult mass here is the cow's weight rather than the mean of the sexes.
- **Pigs:** these modern hyper-prolific herds are further above the trend than GLEAM or the DAD-IS median (2.56). Each sow produces about 9–10% of her own weight per litter, at more than two litters a year.

Caveats specific to this set:

- **Female mass only.** None of the sources reports male weights, so these points are not on the same mass basis as the DAD-IS breeds. Using the mean of the sexes would lower every ratio. As a rough guess (not from the sources), males weighing 1.3–1.7× the females would lower the ratios by about 10–20%.
- **Heavy terminal sires.** The calves were sired by Charolais and crossbred Belgian Blue bulls (1990s) or Brown Swiss bulls (1970s), which raises their birth weights.
- **Young sows.** The sows average 2–3 parities and are lighter than fully grown sows, which raises their ratios.
- **Mixed years for pigs.** Reproduction is from 2025 and weights from 2016–2023. Only piglets born alive are counted.
- **Gaps.** Spain and the Netherlands have national reproduction figures but no sow weight we could verify, so they are not included.

## Accounting for relatedness

Closely related species share traits, so treating 841 species as independent data overstates the precision. Each trait was refit with phylogenetic methods on the Upham et al. (2019) mammal tree, a maximum clade credibility tree. Species not in the tree are dropped, and livestock enter as one point per species. Young mass rate, wild mammals plus the 4 livestock species (N = 810):

| OLS | PGLS (λ) | RMA | Phylogenetic RMA |
|---|---|---:|---:|
| 0.700 ± 0.018 | 0.625 ± 0.036 (0.86) | 0.745 | 0.849 |

- **Phylogenetic signal is strong** (λ = 0.86), and the standard errors roughly double once relatedness is accounted for.
- **The result doesn't depend on the details of the tree.** An earlier version also fitted on a rough tree built from the taxonomy (order, family, genus), and gave nearly the same young-mass-rate exponents (PGLS 0.65 vs 0.63; phylogenetic RMA 0.85 on both).
- **The two kinds of fit now diverge.** After accounting for relatedness, the correlation between log mass and log young mass rate drops from 0.94 to about 0.73. The regression-type fit (PGLS) then gives 0.62–0.63, and the symmetric fit (phylogenetic RMA) 0.85. The symmetric fit is the closer analogue of the ODR used above. Which method is appropriate depends on whether adult mass is treated as known without error, so the defensible range is roughly **0.62–0.85**.
- **The bootstrap intervals in the main fit are too narrow** for the same reason.

## Caveats

1. **Seasonal breeders.** 365 / interbirth interval assumes breeding all year. Among species that report both values, it overestimates litters per year by a median of about 3× for fast breeders. It is used for 90 wild species (mainly rodents, carnivores and primates), which biases their young mass rate upward.
2. **Averages, not individuals.** All traits are species or breed averages, and litters per year applies to a female while she is breeding. Young mass rate is therefore a per-breeding-female rate, not a lifetime or population average.
3. **Remaining data errors.** Some livestock records are still implausible. For example, one cattle breed lists a female weight of 2,085 kg (male 255 kg), probably 208.5 kg; its mean-of-sexes mass is 1,170 kg. Many of the breeds furthest above the trend rest on impossible parturition intervals, sows listed at market weight, or values copied across a country's breeds. See `docs/livestock_top_breeds_verification.md`. Species medians barely change when these are removed, and GLEAM and the vetted commercial records give similar species-level results.
4. **Name matching.** AnAge and PanTHERIA are merged by species name, after converting names to the Upham et al. (2019) taxonomy. Synonyms that taxonomy does not cover remain separate records.
5. **Livestock mass basis.** Using the female's weight for livestock instead (`fao.adult_mass: female`; `tables/livestock_mass_sensitivity.md`) would put livestock on a lighter basis than the wild species, and raises each ratio to the wild trend by 5–30%. Against the phylogenetic trend: cattle 0.78 → 1.00, sheep 1.09 → 1.29, goats 1.01 → 1.14, pigs 2.56 → 2.73. The livestock-only exponent would rise from 0.765 to 0.787. Pigs are the clear outlier either way.
6. **Uncertainty from averaging** — for example, disagreement between AnAge and PanTHERIA, or between male and female birth weights — is not yet carried into the fits.

## Reproducing

```
snakemake -c1                   # everything, including downloading AnAge, PanTHERIA and GLEAM
pytest tests -m "not outputs"   # unit tests
```

The phylogenetic fits need R with ape, phylolm and phytools. Data sources: AnAge Build 15 (July 2023), PanTHERIA 1.0 and FAO GLEAM 2.0 Supplement S1 (data reference year 2010), all downloaded by the pipeline and checked against pinned checksums (`config.yaml`); FAO DAD-IS export (downloaded 19 December 2026, `data/121926_FAO_DAD-IS_export.csv`), the vetted commercial records (`data/vetted_livestock.csv`, sources in `data/vetted_livestock_sources.csv`), and Upham, Esselstyn & Jetz 2019, *PLoS Biol* 17:e3000494 (tree and taxonomy in `data/upham2019/`).
