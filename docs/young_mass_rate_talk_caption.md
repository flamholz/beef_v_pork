# Caption: offspring mass per year vs. adult body mass

Figure: `figures/fecundity_young_mass_rate_talk.png` (PDF: `figures/fecundity_young_mass_rate_talk.pdf`), 2.5 × 2.5 in, made by `snakemake -c1`.

## Short caption (for the slide)

Bigger mammals produce more offspring mass per year, but less per kilogram of body mass. Body mass is the adult female's. Grey points are wild mammal species; coloured points are livestock breeds. The dashed line is the wild-mammal trend. Pigs sit well above it; cattle, sheep and goats sit somewhat above it.

## Full caption (for slide notes, a handout, or a paper)

**Offspring mass produced per year rises with adult body mass, roughly as mass^0.78.** Each point is one wild species or one livestock breed. Offspring mass per year = birth mass × litter size × litters per year.

- **Wild mammals (grey circles; 532 placental species, no bats).** Data from Ernest (2003). Body mass is the average mass of a non-pregnant adult female; litters per year is as reported.
- **Livestock (coloured triangles; 328 breeds).** Data from the FAO DAD-IS breed database: cattle (102 breeds), pigs (40), sheep (127) and goats (59), after removing impossible birth intervals, commercial sows listed at market weight, weight typos and duplicate records. Body mass is the female's weight, matching the wild species. Litters per year is estimated as 365 ÷ the interval between births, hence triangles.
- **Dashed line: wild-mammal trend.** A phylogenetic reduced major axis fit to wild species only, on the Upham et al. (2019) mammal tree (491 species; exponent 0.78). It accounts for the fact that related species resemble each other.
- **Livestock compared with the trend.** For a typical (median) breed: cattle 1.4×, goats 1.5×, sheep 1.6×, pigs 2.9×. Pigs stand out because of large litters (a median of 8 piglets) and about two litters a year.
- **Fit and data choices matter.** An ordinary fit that ignores relatedness is shallower (exponent 0.72); against it, the ruminants sit 1.7–2.0× above the wild trend and pigs about 3.6×. With the larger AnAge + PanTHERIA compilation the phylogenetic trend is steeper (exponent 0.85), and cattle, sheep and goats sit on it (0.8–1.1×, mean-of-sexes mass) while pigs stay well above it (2.6×).

Data sources: Ernest 2003, *Ecology* 84:3402 (Ecological Archives E084-093); FAO Domestic Animal Diversity Information System (DAD-IS) export, downloaded 19 December 2026; mammal phylogeny from Upham, Esselstyn & Jetz 2019, *PLoS Biol.* 17:e3000494. Details and caveats: `docs/young_mass_rate_summary.md`.

## Talking points

- Across 8 orders of magnitude in body mass, from the 4 g desert shrew to the 149 t blue whale, offspring output follows one trend.
- A house mouse produces about 1.7 times its own body mass in offspring each year. A typical cow produces about 5% of her body mass in calves.
- On this measure, domestication changed pigs the most.

# Caption: offspring mass per year as a share of body mass

Figure: `figures/fecundity_young_mass_rate_per_mass_talk.png` (PDF: `figures/fecundity_young_mass_rate_per_mass_talk.pdf`), 2.5 × 2.5 in. Same data as above, with offspring mass per year divided by the adult female's mass.

## Short caption (for the slide)

Per kilogram of body mass, bigger mammals produce less offspring mass each year. Grey points are wild mammal species; coloured points are livestock breeds. The three lines are wild-mammal trends from three fitting methods. They agree for mid-sized mammals but spread apart at livestock sizes. Pigs sit above all three.

## Full caption (for slide notes, a handout, or a paper)

**Offspring mass produced per year, as a percent of the mother's body mass, falls with body mass, roughly as mass^−0.22 to mass^−0.38.** Points as in the figure above: 532 wild species (Ernest 2003) and 328 livestock breeds (FAO DAD-IS), all with adult female mass.

- **Three wild-mammal trends.** All are fits of offspring mass per year against body mass for wild species, divided by body mass for this plot:
  - phylogenetic reduced major axis, dashed (exponent −0.22);
  - orthogonal regression ignoring relatedness, dash-dot (−0.28);
  - phylogenetic least squares, dotted (−0.38).
  The two phylogenetic fits use the Upham et al. (2019) tree. The spread among them is the uncertainty about the trend.
- **Why the lines are not fitted to the plotted values.** Dividing by body mass puts any error in body mass on both axes, which makes ratio-vs-mass fits steeper than they should be. The fits are therefore made before dividing.
- **Livestock compared with the trend.** A breed sits the same factor above a line here as on the plot without dividing by mass. Against the phylogenetic trend, a typical breed is 1.4–1.6× above it for cattle, sheep and goats and 2.9× for pigs. Against the steeper PGLS trend, all four sit further above it at their larger sizes.

Data sources as above. Details: "Production per unit body mass" in `docs/young_mass_rate_summary.md`.

## Talking points

- A house mouse produces more than its own body mass in offspring each year; a typical cow, about 5%; a typical sow, about 14%.
- How steeply this falls with size depends on the fitting method, but every method puts pigs above the wild trend.
