# Young mass production rate vs. adult body mass

How much offspring mass does a mammal produce per year, and how does that scale with adult body mass? This note summarizes the results of the Snakemake pipeline in this repository (`snakemake -c1`). The numbers come from `tables/all_fits.csv`, `tables/power_law_fits.md`, `tables/phylo_fits.md`, `tables/livestock_mass_sensitivity.md` and `results/gleam.csv`; rerun the pipeline to update them.

## Summary

- **Adult mass is the female's throughout.** Wild mammals come from Ernest (2003), whose adult mass is that of a non-pregnant adult female; livestock use the female's weight. This is the usual basis for production-rate studies (e.g. Sibly & Brown 2007; Cerrito & Spear 2022), since young are produced by females.
- **Young mass rate scales as roughly M^0.72–0.79 with adult body mass M**, and the relationship is tight: R = 0.94–0.96 across eight orders of magnitude in mass.
- **Production per unit body mass falls with size.** By the wild-mammal fit, a 20 g mammal produces about half its own mass in young per year (house mice: about 1.7×), and a 500 kg mammal about 3%. The per-mass slope is the rate exponent minus 1: −0.22 to −0.38 depending on the fitting method (see "Production per unit body mass").
- **The scaling comes almost entirely from neonate mass (∝ M^0.98 in wild mammals),** reduced because larger mammals produce fewer young per year (∝ M^−0.28).
- **All five livestock species produce more young mass than wild mammals of the same size, and rabbits and pigs by far the most.** Against the phylogenetic trend, cattle, sheep and goats are 1.4–1.6× above it, pigs 2.9× and rabbits 7.7×. Against the ordinary fit, the ruminants are 1.7–2.0× above it, pigs 3.6× and rabbits 7.8×. Rabbits rest on only 11 breeds, 9 of them French.
- **FAO GLEAM regional defaults give the same picture independently of the breed data.** GLEAM cattle sit at 1.0–1.7× the phylogenetic trend (medians 1.35 dairy, 1.44 beef), and pigs well above it (about 2.2–3.5× for 10–12 piglets per litter).
- **A small vetted set of commercial records agrees.** Cows from USDA breed evaluations sit at 1.7–1.9× the phylogenetic trend, Danish and Irish sows at 4.6–5.0×, and French commercial rabbit does at 9.2×.
- **How far above the trend livestock sit depends on the wild-mammal data.** The phylogenetic RMA exponent ranges from 0.78 (Ernest) to 0.85 (AnAge + PanTHERIA) across compilations, which changes the trend at livestock masses by about 30%. The PGLS slope (0.60–0.63) barely changes; the difference is in the scatter (see "Choice of wild-mammal data").
- **Accounting for relatedness widens the plausible range of the exponent to about 0.62–0.78,** depending on the fitting method. The species are not independent data points (Pagel's λ ≈ 0.88–0.94).

## Data and calculation

Young mass rate (g/yr) = neonate mass × litter size × litters per year.

| Source | Unit | N with young mass rate | Adult mass range |
|---|---|---|---|
| Ernest 2003 | wild placental species (no bats) | 532 (14 orders) | 4 g – 149 t |
| FAO DAD-IS | livestock breeds | 354 (104 cattle, 62 goat, 40 pig, 11 rabbit, 137 sheep); 339 also have adult mass | 4 kg – 850 kg (female) |
| FAO GLEAM 2.0 (reference only, not fitted) | region × production system | 47 (19 cattle, 28 pig) | 64 kg – 750 kg (female) |
| Vetted commercial records (reference only, not fitted) | breed group or national herd | 15 (12 beef cattle, 2 pig, 1 rabbit) | 4.0 kg – 616 kg (female) |

- **Wild mammals: Ernest (2003),** "Life history characteristics of placental nonvolant mammals" (Ecological Archives E084-093), 1,440 species. Its adult mass is the "average mass of a non-pregnant adult female", and for strongly dimorphic species only sources giving female weight were used. It has no bats. Species names are converted to the Upham et al. (2019) taxonomy. The AnAge + PanTHERIA merge used previously is still in the pipeline (`wild.source: anage_pantheria` in `config.yaml`); its masses don't distinguish the sexes.
- **Litters per year.** Ernest reports litters per year directly and has no interbirth intervals, so every wild value is reported. For livestock it is always 365 / parturition interval. (With AnAge + PanTHERIA, 90 species fall back on 365 / interbirth interval, which overestimates for seasonal breeders; they are drawn as open circles.)
- **Adult mass.** Wild masses are female, so livestock adult mass is the female's weight where reported, otherwise the male's (`fao.adult_mass: female`). GLEAM and the vetted records also use female weight.
- **Implausible values are removed by filters**, each logged in `results/filter_log/`. All thresholds are in `config.yaml`, each with its source or marked as a judgment threshold. Livestock (FAO DAD-IS) filters:
  - **Parturition interval** at or below pregnancy length plus the shortest time to the next conception: cattle 25 d, sheep 21 d and goats 28 d (completion of uterine involution), pigs 25 d (3 weeks' lactation plus a 4-day return to oestrus), rabbits 4 d (the intensive 35-day commercial rhythm inseminates does 4 d after kindling; Theau-Clément et al. 2008, *World Rabbit Sci.* 16:65–72). A breed average can't sit at the physiological minimum for an individual. This catches intervals entered in months and pregnancy length entered as the interval.
  - **Commercial pig lines listed at market weight:** Yorkshire, Large White, Landrace, Duroc, Pietrain or Hampshire sows under 150 kg (first-parity commercial sows weigh 190–240 kg). Small native pigs are not affected.
  - **Adult weight typos:** a female more than twice the male's weight (both removed), or more than 4× the species' median female weight.
  - **Exact duplicate records** within a species (same values for every input used): the first is kept, later ones dropped (8 records).
  - **Neonate mass** at least 1/3 of the adult's, and litter size caps (no cattle litter cap below 3, so twinning breeds stay in).
  - **Rabbit kit weight** at least 6.5% of the doe's (`max_neonate_to_adult_ratio_by_species`; only the kit weight is removed). This is a judgment threshold just above the largest ratio among wild leporids in Ernest (*Romerolagus diazi*, 6.2%; wild *Oryctolagus*, 2.5%). It removes two French breeds listing 190–210 g kits from 2.6–2.7 kg does (Russe, Feu; 7–8% of the doe), whose values don't fit commercial kit weights of about 58 g. Neither breed had a full young mass rate, so only the neonate-mass fits change.
- **Quality flags.** `tables/livestock_breeds_vs_wild_trend.csv` has a `qc_flags` column that marks breeds without removing them: `template_interval` (the same interval for 3 or more breeds of one species in one country, suggesting a country default; 149 breeds) and `heavy_litter` (litter mass above 14% of female mass, about the 95th percentile for wild mammals over 20 kg; 9 breeds, some genuinely prolific, including 3 French commercial rabbit lines).
- **Rabbits** were added as a fifth livestock species on 21 December 2026. DAD-IS has 653 rabbit records, but only 11 breeds pass the filters with every input (9 French, 1 Korean, 1 Polish). Pregnancy length is 30.2 d (geometric mean of AnAge and PanTHERIA). In the phylogenetic fits the domestic rabbit is attached beside *Oryctolagus cuniculus*.

## Main fit

Orthogonal distance regression (ODR) on log–log data, with 95% bootstrap intervals (1,000 resamples):

| Data | N | Exponent b | Prefactor a (g/yr at 1 g) | R | Typical fold error |
|---|---:|---|---|---:|---:|
| Wild mammals | 532 | 0.715 [0.696, 0.735] | 1.15 [0.98, 1.34] | 0.94 | 2.3 |
| Livestock breeds | 339 | 0.697 [0.644, 0.749] | 3.00 [1.62, 5.69] | 0.87 | 1.5 |
| Combined | 871 | 0.783 [0.768, 0.799] | 0.82 [0.70, 0.97] | 0.95 | 2.2 |

The livestock-only fit constrains the exponent poorly. Without rabbits it spans little more than one order of magnitude in mass (exponent 0.775 [0.744, 0.809] for the four larger species); the 11 rabbit breeds, small and far above the trend, pull it down to 0.70. The combined fit is pulled toward livestock, because each of the ~330 breeds counts as a separate data point.

## Where the exponent comes from

Because the factors multiply, their exponents roughly add:

| Factor (wild mammals) | Exponent | R |
|---|---|---:|
| Neonate mass | 0.975 [0.960, 0.990] | 0.97 |
| × Litter size | −0.133 [−0.140, −0.126] | −0.66 |
| × Litters per year | −0.132 [−0.144, −0.121] | −0.65 |
| = Young per year | −0.283 [−0.299, −0.269] | −0.78 |
| **Young mass rate (sum ≈ 0.69)** | **0.715 [0.696, 0.735]** | 0.94 |

The sums don't add exactly, because each factor is fitted on the species that have that trait.

Neonate mass does almost all the work. Litter size and litters per year each decline with mass, and they do not compensate for each other: the two are *positively* correlated (r = +0.52, mostly through their shared dependence on body mass; +0.12 after removing it). Species with many litters also tend to have large litters. See `figures/fecundity_calculation.png` and `figures/fecundity_litter_tradeoff.png`.

## Livestock compared with wild mammals

Each species' median breed is compared with two wild-mammal trends at the same adult mass. One is the ODR fit above (exponent 0.715). The other is the phylogenetic RMA fit to wild species on the Upham tree (exponent 0.780; see below), which is the trend line in the presentation figure.

| Species | Median adult mass (female) | Median young mass rate | ODR prediction | Ratio | Ratio, phylogenetic RMA |
|---|---:|---:|---:|---:|---:|
| Cattle | 550 kg | 29 kg/yr | 15 kg/yr | 1.95 | 1.43 |
| Sheep | 55 kg | 5.4 kg/yr | 2.8 kg/yr | 1.91 | 1.62 |
| Goat | 52 kg | 4.7 kg/yr | 2.7 kg/yr | 1.73 | 1.47 |
| Pig | 107 kg | 16 kg/yr | 4.5 kg/yr | 3.58 | 2.91 |
| Rabbit | 5.0 kg | 3.9 kg/yr | 0.51 kg/yr | 7.76 | 7.70 |

The ruminants sit 1.4–2.0× above the wild trend, within the typical 2.3-fold scatter of wild mammals but consistently above it. Pigs are well above either trend, because of large litters (median 8) and about two litters a year. Relative to her own mass, a sow produces about 15% of her body mass in young per year; for cattle the figure is 5%. Rabbits are further above still (median 9 kits per litter, 7.3 litters a year), producing about 80% of the doe's mass in young per year. The French commercial lines (INRA, HYPHARM, HYCOLE grandparent lines; 42-day cycle, 10–12 kits) sit at 11–18×, the older breeds on a 125-day cycle at 1.3–2.2×.

### Independent check: FAO GLEAM regional defaults

DAD-IS breed records are entered by national coordinators and are not vetted centrally. A check of the top-ranked breeds found many implausible values (`docs/livestock_top_breeds_verification.md`). As an independent reference, the pipeline also reads the default herd parameters of FAO's Global Livestock Environmental Assessment Model (GLEAM 2.0, Supplement S1). These are compiled per region and production system from literature, surveys and expert judgment:

- dairy and beef cattle in 10 world regions;
- pigs in backyard, intermediate and industrial systems.

Young mass rate is computed the same way, from GLEAM's adult female weights, offspring birth weight and parturitions per year:

- **Cattle:** one calf per calving, at GLEAM's calving rate.
- **Pigs:** GLEAM's published tables give no litter size, so each pig system is drawn as a range over 6–14 piglets per litter (config `gleam.pig_litter_size`).

GLEAM points are drawn on panel E of `figures/fecundity_calculation.png` and are not used in any fit.

| GLEAM | Regions | Adult mass | Ratio, phylogenetic RMA (median) | Ratio, ODR (median) |
|---|---:|---|---|---|
| Dairy cattle | 10 | 287–750 kg | 1.02–1.55 (1.35) | 1.34–2.14 (1.86) |
| Beef cattle | 9 | 250–650 kg | 1.12–1.67 (1.44) | 1.46–2.28 (1.94) |
| Backyard pigs | 9 | 64–127 kg | 1.7–4.1 at 6–14 piglets | 2.1–5.0 at 6–14 piglets |
| Intermediate pigs | 9 | 174–230 kg | 1.3–3.0 at 6–14 piglets | 1.7–3.9 at 6–14 piglets |
| Industrial pigs | 10 | 175–230 kg | 1.7–4.0 at 6–14 piglets | 2.2–5.2 at 6–14 piglets |

The pig ranges are the medians over regions at 6 and 14 piglets per litter. Adult masses are GLEAM's female weights.

- **Cattle:** GLEAM agrees with the DAD-IS breeds. Cattle sit modestly above the phylogenetic trend (DAD-IS median 1.43).
- **Pigs:** with 10–12 piglets per litter, GLEAM pigs come out at 2.2–3.5× the phylogenetic trend, bracketing the DAD-IS median (2.91). Even at only 6 piglets per litter they are above it (medians 1.3–1.7).

### Independent check: vetted commercial beef cattle, pigs and rabbits

To test the livestock result on measured data, `data/vetted_livestock.csv` holds a small hand-assembled set of commercial records from developed countries. It favours beef cattle, since the question is meat production. Each source value is one row, in the units the source reports, with its table or section; citations are in `data/vetted_livestock_sources.csv`. The `vetted` rule converts the values to the pipeline's units (`results/vetted_livestock.csv`). The records are drawn as stars on panel E of `figures/fecundity_calculation.png` and are not used in any fit.

- **Beef cattle, USDA Meat Animal Research Center breed evaluations.** Each row is one group of first-cross cows (sire breed × Hereford, Angus or composite dams), with cow weight, calving rate and calf birth weight measured on the same cows.
  - 1990s cows (Cycle V): mature weight from the fitted growth curve (Freetly, Kuehn & Cundiff 2011, *J. Anim. Sci.* 89:2373). Calf crop born and birth weight at ages 3–7, 1995–99 (Germplasm Evaluation Progress Report No. 19, Table 9). Hereford, Angus, Brahman, Boran, Tuli and Belgian Blue sires.
  - 1970s cows (Cycle I): weight at 7.5 years, and calf crop born and birth weight at ages 4–8 (Progress Report No. 9, Tables 5 and 6). Hereford × Angus, Jersey, South Devon, Limousin, Simmental and Charolais sires.
- **Pigs: national herd reproduction combined with sow and piglet weights from studies in the same country.** Litters per sow per year and piglets born alive per litter are 2025 national figures presented at InterPIG (reported by Teagasc).
  - Denmark: sow weight 2 days after farrowing (multiparous DanBred sows, Pedersen et al. 2019); piglet birth weight from 12 commercial herds (Riddersholm et al. 2021).
  - Ireland: sow weight at weaning and piglet birth weight from the untreated control group of a Teagasc Moorepark trial (Arnaud et al. 2023).
- **Rabbits: French national farm recording combined with doe and kit weights from research herds.**
  - Kits born alive per litter (9.9) and litters per doe per year are 2024 figures from RENACEB, ITAVI's recording network: 246,307 does on 356 farms, 91% on a 42-day rhythm. RENACEB doesn't report litters per year, so it is rabbits sold per doe per year divided by rabbits sold per litter: 54.6 / 8.0 = 6.8. (A strict 42-day rhythm would give 8.7; the ratio counts all does present, including empty and replacement does.)
  - Kit birth weight, 58 g: 29,207 kits weighed within 24 h, from the AGP22 maternal line of a French breeding company (Garreau et al. 2008).
  - Doe weight, 3.95 kg at third kindling under conventional ad libitum rearing (Rommers 2003, Wageningen thesis). This is a Dutch New Zealand White strain, not a French hybrid.

| Vetted records | N | Female mass | Ratio, phylogenetic RMA (median) | Ratio, ODR (median) |
|---|---|---|---|---|
| Beef cows, 1990s (USDA MARC Cycle V) | 6 | 515–598 kg | 1.66–1.88 (1.83) | 2.28–2.58 (2.50) |
| Beef cows, 1970s (USDA MARC Cycle I) | 6 | 485–616 kg | 1.81–1.89 (1.87) | 2.49–2.59 (2.56) |
| Danish sows (DanBred) | 1 | 238 kg | 5.04 | 6.52 |
| Irish sows (Large White × Landrace) | 1 | 242 kg | 4.62 | 5.99 |
| French rabbit does (RENACEB) | 1 | 3.95 kg | 9.20 | 9.12 |

What the vetted set shows:

- **Beef cattle:** the cows sit above the phylogenetic trend, the same at 1970s and 1990s genetics. That is a little higher than GLEAM beef cattle (median 1.44) and the DAD-IS cattle (1.43).
- **Pigs:** these modern hyper-prolific herds are further above the trend than GLEAM or the DAD-IS median (2.91). Each sow produces about 9–10% of her own weight per litter, at more than two litters a year.
- **Rabbits:** French commercial does sit at 9.2×, inside the spread of the DAD-IS rabbit breeds (geometric mean 6.9×, 1.3–18×) and above every other vetted record. Each doe produces about her own body weight in young per year (3.9 kg from a 3.95 kg doe).

Caveats specific to this set:

- **Heavy terminal sires.** The calves were sired by Charolais and crossbred Belgian Blue bulls (1990s) or Brown Swiss bulls (1970s), which raises their birth weights.
- **Young sows.** The sows average 2–3 parities and are lighter than fully grown sows, which raises their ratios.
- **Mixed years for pigs.** Reproduction is from 2025 and weights from 2016–2023. Only piglets born alive are counted.
- **Gaps.** Spain and the Netherlands have national reproduction figures but no sow weight we could verify, so they are not included.
- **Rabbit doe weight.** Rommers gives 4.5–5 kg for mature medium-sized hybrids; at 4.5 kg the rabbit ratio would fall to about 8.3×.

## Accounting for relatedness

Closely related species share traits, so treating 532 species as independent data overstates the precision. Each trait was refit with phylogenetic methods on the Upham et al. (2019) mammal tree, a maximum clade credibility tree. Species not in the tree are dropped (41 of Ernest's species have names the tree doesn't match), and livestock enter as one point per species. Young mass rate, wild mammals plus the 5 livestock species (N = 496):

| OLS | PGLS (λ) | RMA | Phylogenetic RMA |
|---|---|---:|---:|
| 0.686 ± 0.022 | 0.619 ± 0.040 (0.89) | 0.729 | 0.787 |

- **Phylogenetic signal is strong** (λ = 0.89), and the standard errors roughly double once relatedness is accounted for.
- **The two kinds of fit diverge.** After accounting for relatedness, the correlation between log mass and log young mass rate drops from 0.94 to about 0.78. The regression-type fit (PGLS) then gives 0.62, and the symmetric fit (phylogenetic RMA) 0.78. The symmetric fit is the closer analogue of the ODR used above. Which method is appropriate depends on whether adult mass is treated as known without error, so the defensible range is roughly **0.62–0.78**.
- **The bootstrap intervals in the main fit are too narrow** for the same reason.

### Production per unit body mass

`figures/fecundity_young_mass_rate_per_mass_talk.png` is the presentation figure with the y axis divided by adult mass: offspring mass per year as a percent of the mother's mass. It draws three fits of the *rate* to wild species, each divided by mass (a·M^(b−1)), to show how much the trend depends on the method:

| Fit (young mass rate vs. M, wild) | b | Per-mass slope b − 1 |
|---|---:|---:|
| Phylogenetic RMA, Upham tree (N = 491) | 0.780 | −0.22 |
| ODR, no tree (N = 532) | 0.715 | −0.28 |
| PGLS, Upham tree (N = 491) | 0.617 | −0.38 |

- **The lines agree at 1–10 kg and fan out at livestock masses.** At cattle size (550 kg) the PGLS trend is about 2.5× below the phylogenetic RMA trend.
- **Each breed sits the same factor above a line as on the unnormalized figure,** because points and line are divided by the same mass.
- **The rate is fitted, not rate ÷ mass.** In logs, log(R/M) = log R − log M, so the error in adult mass appears on both axes with opposite signs. That shared error produces a spurious negative correlation (Pearson's "spurious correlation of ratios") and biases errors-in-variables fits toward steeper slopes. Fitting rate ÷ M directly gave a phylogenetic RMA slope of −0.63 and an ODR slope of −0.33, instead of −0.22 and −0.28. For OLS and PGLS the two are algebraically the same (the slope minus 1). The pipeline therefore fits only the rate.

### Deviation from the trend by genus

`figures/fecundity_genus_deviation_talk.png` shows each species' or breed's fold deviation from the phylogenetic RMA trend, as box plots by genus, sorted by median from furthest below the trend to furthest above. It includes the 44 wild genera with at least 3 species (`GENUS_MIN_SPECIES` in `src/lifehist/plot.py`; 326 genera in all) and one box per livestock species. Dividing a species' rate and the trend by the same mass leaves their ratio unchanged, so this is both the fold deviation of the per-mass rate and the rate ratio used elsewhere in this note.

- **Range:** bears (*Ursus*) are lowest (median 0.05×), because cubs are about 0.2–0.5% of the mother's mass. House mice and relatives (*Mus*) are highest (4.9×).
- **Ruminants are typical:** cattle 1.42×, goats 1.45× and sheep 1.65× sit in the middle of the wild genera, next to *Arctocephalus*, *Equus* and *Felis*.
- **Pigs are high:** 2.87×, among high-output small mammals such as *Microtus*, *Peromyscus* and *Lepus*.
- **Rabbits are highest of all:** 7.7× (11 breeds, 1.3–18×), above *Mus*. The single wild *Oryctolagus* species in Ernest is not shown, because its genus has fewer than 3 species; on its own it sits at 4.6×.
- **Wild *Ovis* and *Capra*** sit on the trend (0.95–1.0×). Each includes one domestic form, since Ernest lists *Ovis aries* and *Capra hircus* as ordinary species.
- **Vetted commercial records** are drawn as stars on the cattle, pig and rabbit boxes. The US beef cows sit at 1.7–1.9×, in the upper part of the cattle box. The Danish and Irish sows sit at 4.6–5.0×, near the top of the pig box. The French rabbit does sit at 9.2×, inside the rabbit box.
- **Grey band: 95% bootstrap interval of the trend.** `scripts/phylo_boot.R` (rule `phylo_boot_upham`, config `phylo_bootstrap`) resamples the 491 wild species on the tree with replacement and refits the phylogenetic RMA 1,000 times. A species drawn more than once is attached as a sister tip 0.01 Myr away (a judgment, matching the domestic tips). Pagel's λ is fixed at its full-data estimate (0.968), because near-identical duplicate tips otherwise push the estimate to 1. The slope's 95% interval is 0.730–0.799. The full-data slope is 0.780, but the bootstrap median is 0.765, so resampling pulls the slope slightly low. The band is evaluated at each box's median mass, so it steps from box to box, and spans about 0.8–1.2× the trend. It covers sampling uncertainty only, which is much smaller than the differences between fitting methods (see "Production per unit body mass").

### Litter size by genus

`figures/fecundity_genus_litter_size_talk.png` shows litter size as box plots by genus, ordered by the geometric mean adult female mass of each genus (or of each livestock species' breeds), lightest left. It has 128 wild genera with at least 3 species with a litter size and the five livestock species, at 10 × 3 in; faint lines mark where the order passes 10 g, 100 g, 1 kg, 10 kg, 100 kg and 10 t.

- Litters of 4–8 are common below 1 kg; above about 10 kg most genera have single young.
- Pigs (149 breeds, median 9.8) and rabbits (98 breeds, median 7) have far larger litters than any wild genus of their mass. Wild *Sus* has about 4. (These boxes include every breed with a litter size and female mass, not only the 11 rabbit breeds with a full young mass rate.)
- Sheep and goats sit among the wild bovids, mostly 1–2. One sheep record (Dzhaidara, Tajikistan, 8.75) is almost certainly an entry error, and drives the sheep whisker to 8 (see `docs/livestock_top_breeds_verification.md`, "Follow-up: small-ruminant litter sizes"; not filtered).
- The stars are the two vetted sow records (15.4 and 18.9 born alive) and the French rabbit does (9.9 born alive). The vetted cattle records have no litter size.

### Deviation from the trend vs. litter size

`figures/fecundity_genus_litter_deviation_talk.png` plots each wild genus's geometric mean fold deviation from the phylogenetic RMA trend against its geometric mean litter size (the same 44 genera as the deviation box plot). Each livestock group is drawn as a large marker at the geometric mean of its DAD-IS breeds, with bars spanning ×/÷ one geometric standard deviation on each axis; the individual breeds are not shown. Vetted records with a litter size (the Danish and Irish sows, the French rabbit does) are stars.

The x axis is labelled "offspring per birth". The vetted records count young born alive, but the wild data and DAD-IS don't say whether stillborn young are included. A grey band spans ×/÷ one geometric SD of all 532 wild species about the trend (×/÷ 2.4, or 0.41–2.4×; `wild_scatter_gsd` in `src/lifehist/plot.py`), so the band and the livestock bars use the same statistic. The trend's own 95% bootstrap interval is much narrower and depends on mass (0.84–1.09× at the wild geometric mean mass of 2.2 kg, 0.71–1.12× at 500 kg), so it is given in the caption and not drawn. The legend is kept to short labels; counts and statistics are in the caption (`docs/fecundity_genus_litter_deviation_talk_caption.md`).

- **Among wild genera, larger litters go only weakly with higher output** (Spearman ρ = 0.23, n = 44, p = 0.13). With every genus (n = 326) the correlation is clearer (ρ = 0.32, p < 0.001).
- **Livestock** (geometric means): cattle litter 1.0, 1.4×; sheep and goats 1.5, 1.6×; pigs 8.1, 2.9×; rabbits 8.6, 6.9×. Pigs and rabbits are near or above the top of the wild genera with similar litters. Cattle and sheep and goats fall inside the wild scatter band; pigs sit just above it and rabbits well above.
- **Spread** (geometric SD, litter size; fold deviation): cattle 1.04, 1.24; sheep and goats 1.26, 1.35; pigs 1.24, 1.51; rabbits 1.28, 2.28. The rabbit spread is widest because DAD-IS mixes 42-day commercial lines with older breeds on 125-day cycles.
- **Vetted records:** the sows (15.4 and 18.9 born alive; 4.6–5.0×) sit at larger litters than the pig mean but similar deviation. The French does (9.9; 9.2×) sit above the rabbit mean.

### Choice of wild-mammal data

The phylogenetic RMA exponent is close to the PGLS slope divided by the phylogenetic correlation, so it rises as the scatter grows. Different compilations of wild-mammal data therefore give different exponents even when the underlying slope is the same. Young mass rate, wild species only, on the Upham tree:

| Wild data | Mass basis | N | PGLS | Phylo. r | Phylo. RMA | Trend at 550 kg |
|---|---|---:|---:|---:|---:|---:|
| Ernest 2003 (default) | female | 491 | 0.617 | 0.78 | 0.780 | 20 kg/yr |
| AnAge alone, reported litters/yr only | sexes not distinguished | 595 | 0.613 | 0.77 | 0.779 | 19 kg/yr |
| AnAge alone | sexes not distinguished | 647 | 0.603 | 0.75 | 0.792 | 21 kg/yr |
| AnAge + PanTHERIA, reported litters/yr only | sexes not distinguished | 724 | 0.634 | 0.77 | 0.810 | 23 kg/yr |
| Cerrito & Spear 2022 | mostly female | 749 | 0.634 | 0.75 | 0.831 | 28 kg/yr |
| AnAge + PanTHERIA (previous default) | sexes not distinguished | 806 | 0.624 | 0.73 | 0.846 | 30 kg/yr |

- **The PGLS slope is stable (0.60–0.63); the scatter is not.** Species whose litters per year is inferred from an interbirth interval are the noisiest. Dropping them lowers the AnAge + PanTHERIA exponent from 0.846 to 0.810, and AnAge alone from 0.792 to 0.779, the same as Ernest.
- **It is not about bats or about female mass.** Dropping bats from AnAge + PanTHERIA changes the exponent only from 0.846 to 0.835. On the species Ernest and AnAge + PanTHERIA share, the two give the same exponent (0.775 and 0.774).
- **Consequence:** at livestock body masses the trend differs by about 30% between compilations, and every livestock ratio to it shifts by the same factor. Before the current livestock filters, AnAge + PanTHERIA with mean-of-sexes livestock mass (the previous default) put cattle at 0.78× the phylogenetic trend and pigs at 2.56×, while Ernest with female mass put them at 1.47× and 3.62× (1.43× and 2.91× after the filters). Pigs are well above the trend either way; whether cattle, sheep and goats are above it or on it depends on this choice.
- Ernest 2003 is the default because it is the only one of these compilations whose adult mass is female throughout. Cerrito & Spear (2022; data on OSF) use female mass where available, but female and averaged values are mixed without a per-value flag. Only Ernest and AnAge + PanTHERIA are in the pipeline; the other rows were fitted separately with the same code.

## Caveats

1. **Wild-mammal coverage.** Ernest 2003 gives a young mass rate for 532 species, against 841 for AnAge + PanTHERIA. It has no bats, and species without a reported litters per year are left out (it has no interbirth intervals to fall back on). See "Choice of wild-mammal data" for how much this matters.
2. **Averages, not individuals.** All traits are species or breed averages, and litters per year applies to a female while she is breeding. Young mass rate is therefore a per-breeding-female rate, not a lifetime or population average.
3. **Remaining data errors.** The filters catch impossible intervals, commercial sows listed at market weight, gross weight typos and exact duplicates, but not values that are wrong yet possible. Several breeds furthest above the trend still sit near physiological limits. The top two pig breeds (Jeju Gilgal Black Pig, Korea; Moura, Brazil; both about 6× the trend) list 89–104 kg sows with about 2.4–2.5 litters a year. Checked against outside sources, both female weights are about half the sow's real weight: Embrapa measured first-litter Moura sows at 188 kg, and the Jeju weight matches the record's own slaughter weight (carcass ÷ dressing). With literature values both fall to about 3.4–4.7×. A possible flag, female weight ≤ 1.1 × carcass weight ÷ dressing %, would catch 64 breeds, including the top three pigs; it is not implemented. Many breeds share country-default intervals (flagged `template_interval`). See `docs/livestock_top_breeds_verification.md`: the main part was written before these filters, and the Jeju/Moura check is in its "Follow-up" section. The filters lowered the pig median from 3.62 to 2.91 and barely moved the ruminants; GLEAM and the vetted commercial records give similar species-level results.
4. **Name matching.** Ernest's species names predate the 2005 taxonomy. They are converted to the Upham et al. (2019) taxonomy where the taxonomy file allows; 41 species with a young mass rate don't match a tree tip and are left out of the phylogenetic fits.
5. **Few rabbit records.** Only 11 rabbit breeds pass, 9 of them French; 7 are commercial or research lines (HYCOLE, HYPHARM, INRA); 5 share a 42-day interval (flagged `template_interval`). They span 1.3–18× the trend, so the rabbit median depends on which breeds happen to be in DAD-IS. The single vetted rabbit record (9.2×) is above the DAD-IS median (7.7×) but supports the conclusion that rabbits sit furthest above the trend.
6. **Livestock mass basis.** Using the mean of male and female weights for livestock instead (`fao.adult_mass: sex_mean`; `tables/livestock_mass_sensitivity.md`) would put livestock on a heavier basis than the female wild masses, and lowers each ratio to the wild trend by 5–20%. Against the phylogenetic trend: cattle 1.43 → 1.14, sheep 1.62 → 1.40, goats 1.47 → 1.28, pigs 2.91 → 2.77 (rabbits: 7.70 on either basis, because the median breed mass is 5 kg either way).
7. **Uncertainty from averaging** — for example, between male and female birth weights — is not yet carried into the fits.

## Reproducing

```
snakemake -c1                   # everything, including downloading Ernest 2003 and GLEAM
pytest tests -m "not outputs"   # unit tests
```

The phylogenetic fits need R with ape, phylolm and phytools. Data sources: Ernest 2003 (Ecology 84:3402, Ecological Archives E084-093), FAO GLEAM 2.0 Supplement S1 (data reference year 2010), both downloaded by the pipeline and checked against pinned checksums (`config.yaml`); AnAge Build 15 and PanTHERIA 1.0 are also downloaded when `wild.source: anage_pantheria`; FAO DAD-IS export (downloaded 19 December 2026, `data/121926_FAO_DAD-IS_export.csv`), the vetted commercial records (`data/vetted_livestock.csv`, sources in `data/vetted_livestock_sources.csv`), and Upham, Esselstyn & Jetz 2019, *PLoS Biol* 17:e3000494 (tree and taxonomy in `data/upham2019/`).
