# Caption: offspring mass per year vs. adult body mass

Figure: `figures/fecundity_young_mass_rate_talk.png` (PDF: `figures/fecundity_young_mass_rate_talk.pdf`), 2.5 × 2.5 in, made by `snakemake -c1`.

## Short caption (for the slide)

Bigger mammals produce more offspring mass per year, but less per kilogram of body mass. Body mass is the adult female's. Grey points are wild mammal species; coloured points are livestock breeds. The dashed line is the wild-mammal trend. Rabbits and pigs sit well above it; cattle, sheep and goats sit somewhat above it.

## Full caption (for slide notes, a handout, or a paper)

**Offspring mass produced per year rises with adult body mass, roughly as mass^0.78.** Each point is one wild species or one livestock breed. Offspring mass per year = birth mass × litter size × litters per year.

- **Wild mammals (grey circles; 532 placental species, no bats).** Data from Ernest (2003). Body mass is the average mass of a non-pregnant adult female; litters per year is as reported.
- **Livestock (coloured triangles; 339 breeds).** Data from the FAO DAD-IS breed database: cattle (102 breeds), pigs (40), sheep (127), goats (59) and rabbits (11, 9 of them French), after removing impossible birth intervals, commercial sows listed at market weight, weight typos and duplicate records. Body mass is the female's weight, matching the wild species. Litters per year is estimated as 365 ÷ the interval between births, hence triangles.
- **Dashed line: wild-mammal trend.** A phylogenetic reduced major axis fit to wild species only, on the Upham et al. (2019) mammal tree (491 species; exponent 0.78). It accounts for the fact that related species resemble each other.
- **Livestock compared with the trend.** For a typical (median) breed: cattle 1.4×, goats 1.5×, sheep 1.6×, pigs 2.9×, rabbits 7.7×. Pigs stand out because of large litters (a median of 8 piglets) and about two litters a year; rabbits because of large litters (a median of 9 kits) and up to 8–9 litters a year in commercial lines.
- **Fit and data choices matter.** An ordinary fit that ignores relatedness is shallower (exponent 0.72); against it, the ruminants sit 1.7–2.0× above the wild trend and pigs about 3.6×. With the larger AnAge + PanTHERIA compilation the phylogenetic trend is steeper (exponent 0.85), and cattle, sheep and goats sit on it (0.8–1.1×, mean-of-sexes mass) while pigs stay well above it (2.6×).

Data sources: Ernest 2003, *Ecology* 84:3402 (Ecological Archives E084-093); FAO Domestic Animal Diversity Information System (DAD-IS) export, downloaded 19 December 2026; mammal phylogeny from Upham, Esselstyn & Jetz 2019, *PLoS Biol.* 17:e3000494. Details and caveats: `docs/young_mass_rate_summary.md`.

## Talking points

- Across 8 orders of magnitude in body mass, from the 4 g desert shrew to the 149 t blue whale, offspring output follows one trend.
- A house mouse produces about 1.7 times its own body mass in offspring each year. A typical cow produces about 5% of her body mass in calves.
- On this measure, domestication changed pigs and rabbits the most.

# Caption: offspring mass per year as a share of body mass

Figure: `figures/fecundity_young_mass_rate_per_mass_talk.png` (PDF: `figures/fecundity_young_mass_rate_per_mass_talk.pdf`), 2.5 × 2.5 in. Same data as above, with offspring mass per year divided by the adult female's mass.

## Short caption (for the slide)

Per kilogram of body mass, bigger mammals produce less offspring mass each year. Grey points are wild mammal species; coloured points are livestock breeds. The three lines are wild-mammal trends from three fitting methods. They agree for mid-sized mammals but spread apart at livestock sizes. Pigs sit above all three.

## Full caption (for slide notes, a handout, or a paper)

**Offspring mass produced per year, as a percent of the mother's body mass, falls with body mass, roughly as mass^−0.22 to mass^−0.38.** Points as in the figure above: 532 wild species (Ernest 2003) and 339 livestock breeds (FAO DAD-IS), all with adult female mass.

- **Three wild-mammal trends.** All are fits of offspring mass per year against body mass for wild species, divided by body mass for this plot:
  - phylogenetic reduced major axis, dashed (exponent −0.22);
  - orthogonal regression ignoring relatedness, dash-dot (−0.28);
  - phylogenetic least squares, dotted (−0.38).
  The two phylogenetic fits use the Upham et al. (2019) tree. The spread among them is the uncertainty about the trend.
- **Why the lines are not fitted to the plotted values.** Dividing by body mass puts any error in body mass on both axes, which makes ratio-vs-mass fits steeper than they should be. The fits are therefore made before dividing.
- **Livestock compared with the trend.** A breed sits the same factor above a line here as on the plot without dividing by mass. Against the phylogenetic trend, a typical breed is 1.4–1.6× above it for cattle, sheep and goats, 2.9× for pigs and 7.7× for rabbits. Against the steeper PGLS trend, all four sit further above it at their larger sizes.

Data sources as above. Details: "Production per unit body mass" in `docs/young_mass_rate_summary.md`.

## Talking points

- A house mouse produces more than its own body mass in offspring each year; a typical cow, about 5%; a typical sow, about 14%; a typical farmed rabbit doe, about 80%.
- How steeply this falls with size depends on the fitting method, but every method puts pigs above the wild trend.

# Caption: deviation from the wild-mammal trend, by genus

Figure: `figures/fecundity_genus_deviation_talk.png` (PDF: `figures/fecundity_genus_deviation_talk.pdf`), 6.5 × 2.6 in.

## Short caption (for the slide)

How far each group sits above or below the wild-mammal trend in offspring mass per year, relative to body size. Grey boxes are wild genera; coloured boxes are livestock breeds; stars are vetted commercial herds. The grey band is the uncertainty in the trend. Cattle, sheep and goats are in the middle of the wild range; pigs are near the top, with mice and voles; rabbits are above every wild genus.

## Full caption (for slide notes, a handout, or a paper)

**Fold deviation from the wild-mammal trend of offspring mass per year per unit body mass,** for each wild species (Ernest 2003) and livestock breed (FAO DAD-IS), grouped by genus and sorted by median. The trend is the phylogenetic reduced major axis fit to wild species on the Upham et al. (2019) tree (the dashed line in the figures above). 1× is on the trend; the axis is logarithmic.

- **Boxes:** the box is the middle half of the values; whiskers span the full range; each point is one species or breed.
- **Wild genera (grey):** the 44 genera with at least 3 species with data. Bears are lowest (median 0.05×; cubs are tiny relative to the mother), and *Mus* highest (4.9×).
- **Livestock (coloured):** cattle (102 breeds) 1.4×, goats (59) 1.5×, sheep (127) 1.7×, pigs (40) 2.9×, rabbits (11) 7.7×.
- **Stars: vetted commercial records.** 12 US beef cow groups from USDA breed evaluations sit at 1.7–1.9×. Danish and Irish national sow herds sit at 4.6–5.0×. French commercial rabbit does (national farm recording, 2024) sit at 9.2×.
- **Grey band: 95% bootstrap interval of the trend** (1,000 resamples of wild species, refit on the tree). It is shown at each group's median body mass and spans about 0.8–1.2×. Fitting methods differ by more than this; see the per-mass figure.
- Wild *Ovis* and *Capra* each include one domestic form listed in Ernest (2003) as a species.

Data sources as above. Details: "Deviation from the trend by genus" in `docs/young_mass_rate_summary.md`.

## Talking points

- Relative to body size, cattle, sheep and goats are unremarkable mammals: many wild genera produce as much.
- Pigs produce offspring mass at the rate of a vole or a deer mouse, scaled up to 100 kg.
- Commercial rabbits go further: about 9× the trend across French commercial farms (vetted), and 11–18× for the commercial lines in DAD-IS, on a 42-day breeding cycle.
- Bears are the opposite extreme: tiny cubs, about 1/20th of the trend.

# Caption: litter size by genus

Figure: `figures/fecundity_genus_litter_size_talk.png` (PDF: `figures/fecundity_genus_litter_size_talk.pdf`), 10 × 3 in.

## Short caption (for the slide)

Litter size across mammal genera, ordered from the lightest genus (left) to the heaviest (right). Grey boxes are wild genera; coloured boxes are livestock breeds. Small mammals often have litters of 4–8; most mammals over 10 kg have one young at a time. Pigs and rabbits have far bigger litters than wild mammals of their size.

## Full caption (for slide notes, a handout, or a paper)

**Litter size (young per litter) by genus,** for 128 wild genera with at least 3 species with data (Ernest 2003) and five livestock species (FAO DAD-IS breeds), ordered by the geometric mean adult female mass of the genus or species. Faint vertical lines mark where the order passes each power of ten in mass. The axis is logarithmic.

- **Boxes:** the middle half of the values; whiskers span the full range; each point is one species or breed.
- **Livestock:** pigs (149 breeds, median 9.8 piglets) and rabbits (98 breeds, median 7 kits) are far above every wild genus of their mass, including wild boar (*Sus*, about 4). Cattle, sheep and goats have 1–2.
- **Stars:** vetted Danish and Irish national sow herds (15.4 and 18.9 piglets born alive per litter) and French commercial rabbit does (9.9 kits born alive per litter).
- The sheep maximum of 8.75 (Dzhaidara, Tajikistan) is almost certainly a data-entry error and is not filtered.

## Talking points

- Litter size falls with body size, but domestication broke the pattern for pigs and rabbits.

# Caption: deviation from the trend vs. litter size

Figure: `figures/fecundity_genus_litter_deviation_talk.png` (PDF: `figures/fecundity_genus_litter_deviation_talk.pdf`), 2.8 × 2.8 in. The same caption is in `docs/fecundity_genus_litter_deviation_talk_caption.md`.

## Short caption (for the slide)

Mammals with bigger litters tend to produce more offspring mass for their size, but only loosely. The grey band shows how far typical wild species sit from the trend. Pigs and rabbits pair big litters with high output. Cattle, sheep and goats sit somewhat above the wild-mammal trend with one or two young.

## Full caption (for slide notes, a handout, or a paper)

**Offspring mass per year relative to the wild-mammal trend, against offspring per birth (litter size).** The y axis is each group's offspring mass per year divided by the wild-mammal trend at its adult female mass. The trend is a phylogenetic reduced major axis fit to 491 wild species (Ernest 2003, on the Upham et al. 2019 tree), drawn as the dashed line at 1×. Both axes are logarithmic. The vetted records count offspring born alive. The wild data and the FAO breed records give litter size without saying whether stillborn young are included. The difference is small for most groups, but likely largest for pigs, whose large litters include the most stillborn young.

- **Grey band: scatter of wild species about the trend.** The band spans ×/÷ one geometric standard deviation (×/÷ 2.4, or 0.41–2.4×) of the deviations from the trend for all 532 wild species with data (including 41 not matched to the tree). It holds 68% of them. This is the same statistic as the bars on the livestock markers. Cattle, sheep and goats fall inside it; pigs sit just above it.
- **Uncertainty of the trend itself is much smaller.** Refitting the trend to 1,000 bootstrap resamples of the 491 wild species on the tree gives a 95% interval of 0.84–1.09× at the wild species' geometric mean mass (2.2 kg). The interval widens away from that mass, to 0.71–1.12× at cattle size (500 kg). It is not drawn, because it depends on mass and this figure has no mass axis.
- **Wild genera (grey points).** The 44 wild genera with at least 3 species with data, each at the geometric mean over its species. Larger litters go only weakly with higher output (Spearman ρ = 0.23, p = 0.13). Across all 326 genera the correlation is clearer (ρ = 0.32, p < 0.001).
- **FAO breeds (coloured dots with bars).** Each dot is the geometric mean over a livestock group's breeds in the FAO DAD-IS database, after filtering. The bars span ×/÷ one geometric standard deviation across breeds on each axis.

  | Group | Breeds | Offspring per birth | Fold above trend |
  |---|---:|---|---|
  | Cattle | 102 | 1.0 (×/÷ 1.04) | 1.4 (×/÷ 1.24) |
  | Sheep and goats | 186 | 1.5 (×/÷ 1.26) | 1.6 (×/÷ 1.35) |
  | Pigs | 40 | 8.1 (×/÷ 1.24) | 2.9 (×/÷ 1.51) |
  | Rabbits | 11 | 8.6 (×/÷ 1.28) | 6.9 (×/÷ 2.28) |

  Rabbit breeds vary most in output, because the database mixes intensive commercial lines with traditional breeds.
- **Vetted records (stars).** Commercial herd figures checked against published sources, drawn when they report a litter size:
  - Danish sows: 18.9 piglets born alive per litter, 5.0× the trend.
  - Irish sows: 15.4 piglets born alive per litter, 4.6× the trend.
  - French commercial rabbit does: 9.9 kits born alive per litter, 9.2× the trend.

  For the sows, reproduction comes from national herd figures for 2025 and weights from studies in the same country. For the rabbits, reproduction comes from French farm recording for 2024, kit weight from a French breeding line, and doe weight from a Dutch research herd. Sources are in `data/vetted_livestock_sources.csv`.

## Talking points

- Big litters alone don't guarantee high output: many wild genera with 4–6 young per litter sit below the trend.
- Pigs and rabbits combine big litters with frequent breeding.
