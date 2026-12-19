# Young mass production rate vs. adult body mass

How much offspring mass does a mammal produce per year, and how does that scale with adult body mass? This note summarizes the results of the Snakemake pipeline in this repository (`snakemake -c1`). The numbers come from `tables/all_fits.csv`, `tables/power_law_fits.md` and `tables/phylo_fits.md`; rerun the pipeline to update them.

## Summary

- **Young mass rate scales as roughly M^0.73–0.78 with adult body mass M**, and the relationship is tight: R = 0.94–0.96 across eight orders of magnitude in mass.
- **Production per unit body mass falls with size.** By the wild-mammal fit, a 20 g mammal produces about half its own mass in young per year (house mice: about 1.8×), and a 500 kg mammal about 3%.
- **The scaling comes almost entirely from neonate mass (∝ M^0.91–0.96),** reduced slightly because larger mammals produce fewer young per year (∝ M^−0.18 in wild mammals).
- **Livestock produce more young mass than wild mammals of the same size, but how much depends on the trend line.** Against the ordinary fit, about 1.6–1.9× for cattle, sheep and goats and about 4× for pigs. Against the steeper phylogenetic fit, cattle sit on the wild-mammal trend, sheep and goats are 1.1–1.3× above it, and pigs remain clearly above it (2.7×).
- **Accounting for relatedness widens the plausible range of the exponent to about 0.63–0.85,** depending on the fitting method. The species are not independent data points (Pagel's λ ≈ 0.85–0.95).

## Data and calculation

Young mass rate (g/yr) = neonate mass × litter size × litters per year.

| Source | Unit | N with young mass rate | Adult mass range |
|---|---|---|---|
| AnAge + PanTHERIA, merged | wild placental species | 826 (20 orders) | 2 g – 145 t |
| FAO DAD-IS | livestock breeds | 354 (105 cattle, 64 goat, 46 pig, 139 sheep); 338 also have adult mass | 13 kg – 2,085 kg |

- **Litters per year.** For wild mammals, the reported value is used when available (718 species). Otherwise it is 365 / interbirth interval (108 species, marked in the figures: open circles, or triangles in the presentation figure), which overestimates for seasonal breeders. For livestock it is always 365 / parturition interval.
- **Livestock adult mass** is the female's weight where reported. Wild-mammal adult masses are not specific to either sex.
- **Implausible values are removed by filters**, each logged in `results/filter_log/`. Examples: intervals shorter than pregnancy length + 15 days, and neonates of at least 1/3 of the adult's mass in livestock. All thresholds are in `config.yaml`.

## Main fit

Orthogonal distance regression (ODR) on log–log data, with 95% bootstrap intervals (1,000 resamples):

| Data | N | Exponent b | Prefactor a (g/yr at 1 g) | R | Typical fold error |
|---|---:|---|---|---:|---:|
| Wild mammals | 826 | 0.729 [0.713, 0.746] | 1.03 [0.90, 1.18] | 0.94 | 2.5 |
| Livestock breeds | 338 | 0.786 [0.748, 0.821] | 1.04 [0.69, 1.60] | 0.90 | 1.5 |
| Combined | 1,164 | 0.780 [0.768, 0.792] | 0.82 [0.73, 0.93] | 0.96 | 2.4 |

The livestock-only fit spans little more than one order of magnitude in mass, so on its own it constrains the exponent poorly. The combined fit is pulled toward livestock, because each of the ~340 breeds counts as a separate data point.

## Where the exponent comes from

Because the factors multiply, their exponents roughly add:

| Factor (wild mammals) | Exponent | R |
|---|---|---:|
| Neonate mass | 0.910 [0.896, 0.923] | 0.97 |
| × Litter size | −0.059 [−0.066, −0.052] | −0.29 |
| × Litters per year | −0.107 [−0.117, −0.096] | −0.49 |
| = Young per year | −0.185 [−0.201, −0.168] | −0.49 |
| **Young mass rate (sum ≈ 0.73)** | **0.729 [0.713, 0.746]** | 0.94 |

The sums don't add exactly, because each factor is fitted on the species that have that trait.

Neonate mass does almost all the work. Litter size and litters per year each decline weakly with mass, and they do not compensate for each other: the two are *positively* correlated (r = +0.48; +0.41 after removing the effect of body mass). Species with many litters also tend to have large litters. See `figures/fecundity_calculation.png` and `figures/fecundity_litter_tradeoff.png`.

## Livestock compared with wild mammals

Each species' median breed, compared with two wild-mammal trends at the same adult mass: the ODR fit above (exponent 0.73), and the phylogenetic RMA fit to wild species on the Upham tree (exponent 0.85; see below), which is the trend line in the presentation figure:

| Species | Median adult mass | Median young mass rate | ODR prediction | Ratio | Ratio, phylogenetic RMA |
|---|---:|---:|---:|---:|---:|
| Cattle | 550 kg | 30 kg/yr | 16 kg/yr | 1.9 | 1.0 |
| Sheep | 55 kg | 5.4 kg/yr | 3.0 kg/yr | 1.8 | 1.3 |
| Goat | 54 kg | 4.7 kg/yr | 2.9 kg/yr | 1.6 | 1.1 |
| Pig | 110 kg | 21 kg/yr | 4.9 kg/yr | 4.3 | 2.7 |

The ruminants sit within the typical 2.5-fold scatter of wild mammals around the ODR fit, though consistently above it; against the steeper phylogenetic trend, they are close to the wild-mammal expectation. Pigs are above either trend, because of large litters (median 8) and more than two litters a year. Relative to the mother's own mass, a sow produces about 14% of her body mass in young per year; for cattle the figure is 5%.

## Accounting for relatedness

Closely related species share traits, so treating 826 species as independent data overstates the precision. Each trait was refit with phylogenetic methods on two trees:

- a tree built from the taxonomy;
- the Upham et al. (2019) mammal tree, a maximum clade credibility tree.

Livestock enter as one point per species. Young mass rate, wild mammals plus the 4 livestock species:

| Tree | N | OLS | PGLS (λ) | RMA | Phylogenetic RMA |
|---|---:|---|---|---:|---:|
| Taxonomy | 830 | 0.699 ± 0.017 | 0.649 ± 0.034 (0.89) | 0.744 | 0.851 |
| Upham 2019 | 797 | 0.699 ± 0.018 | 0.628 ± 0.036 (0.85) | 0.745 | 0.850 |

- **Phylogenetic signal is strong** (λ = 0.85–0.89), and the standard errors roughly double once relatedness is accounted for.
- **The two trees give nearly identical results**, so the conclusion doesn't depend on the details of the tree.
- **The two kinds of fit now diverge.** After accounting for relatedness, the correlation between log mass and log young mass rate drops from 0.94 to about 0.73. The regression-type fit (PGLS) then gives 0.63, and the symmetric fit (phylogenetic RMA) 0.85. The symmetric fit is the closer analogue of the ODR used above. Which method is appropriate depends on whether adult mass is treated as known without error, so the defensible range is roughly **0.63–0.85**.
- **The bootstrap intervals in the main fit are too narrow** for the same reason.

## Caveats

1. **Seasonal breeders.** 365 / interbirth interval assumes breeding all year. Among species that report both values, it overestimates litters per year by a median of about 3× for fast breeders. It is used for 108 wild species (mainly carnivores, rodents and primates), which biases their young mass rate upward.
2. **Averages, not individuals.** All traits are species or breed averages, and litters per year applies to a female while she is breeding. Young mass rate is therefore a per-breeding-female rate, not a lifetime or population average.
3. **Remaining data errors.** A few livestock records are still implausible. For example, one cattle breed lists an adult weight of 2,085 kg, probably 208.5 kg. Wild-mammal adult masses are not specific to either sex.
4. **Name matching.** AnAge and PanTHERIA are merged by species name, after converting names to the Upham et al. (2019) taxonomy. Synonyms that taxonomy does not cover remain separate records.
5. **Uncertainty from averaging** — for example, disagreement between AnAge and PanTHERIA, or between male and female birth weights — is not yet carried into the fits.

## Reproducing

```
snakemake -c1                   # everything, including downloading AnAge and PanTHERIA
pytest tests -m "not outputs"   # unit tests
```

The phylogenetic fits need R with ape, phylolm and phytools. Data sources: AnAge Build 15 (July 2023) and PanTHERIA 1.0, both downloaded by the pipeline and checked against pinned checksums (`config.yaml`); FAO DAD-IS export (March 2025), and Upham, Esselstyn & Jetz 2019, *PLoS Biol* 17:e3000494 (tree and taxonomy in `data/upham2019/`).
