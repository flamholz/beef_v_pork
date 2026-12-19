# Caption: offspring mass per year vs. adult body mass

Figure: `figures/fecundity_young_mass_rate_talk.png` (PDF: `figures/fecundity_young_mass_rate_talk.pdf`), 2.5 × 2.5 in, made by `snakemake -c1`.

## Short caption (for the slide)

Bigger mammals produce more offspring mass per year, but less per kilogram of body mass. Grey points are wild mammal species; coloured points are livestock breeds. The dashed line is the wild-mammal trend. Pigs sit well above it; cattle, sheep and goats sit close to it.

## Full caption (for slide notes, a handout, or a paper)

**Offspring mass produced per year rises with adult body mass, roughly as mass^0.85.** Each point is one wild species or one livestock breed. Offspring mass per year = birth mass × litter size × litters per year.

- **Wild mammals (grey; 826 placental species).** Data from AnAge (Build 15) and PanTHERIA 1.0. Circles: litters per year as reported (718 species). Triangles: litters per year estimated as 365 days ÷ interval between births (108 species, mainly carnivores, rodents and primates). This assumes breeding all year round, so it probably overstates output for seasonal breeders.
- **Livestock (coloured; 338 breeds).** Data from the FAO DAD-IS breed database: cattle (103 breeds), pigs (45), sheep (129) and goats (61). Body mass is the female's weight where reported. For wild species it is a single adult mass per species that does not distinguish the sexes (the geometric mean of the AnAge and PanTHERIA values where both exist). Litters per year is 365 ÷ the interval between births.
- **Dashed line: wild-mammal trend.** A phylogenetic reduced major axis fit to wild species only, on the Upham et al. (2019) mammal tree (793 species; exponent 0.85). It accounts for the fact that related species resemble each other.
- **Livestock compared with the trend.** For a typical (median) breed: cattle 1.0×, goats 1.1×, sheep 1.3×, pigs 2.7×. Pigs stand out because of large litters (a median of 8 piglets) and more than two litters a year.
- **Fit choice matters.** An ordinary fit that ignores relatedness is shallower (exponent 0.73). Against it, the ruminants sit 1.6–1.9× above the wild trend and pigs about 4×.

Data sources: AnAge (Tacutu et al. 2013, *Nucleic Acids Res.* 41:D1027); PanTHERIA (Jones et al. 2009, *Ecology* 90:2648); FAO Domestic Animal Diversity Information System (DAD-IS) export, March 2025; mammal phylogeny from Upham, Esselstyn & Jetz 2019, *PLoS Biol.* 17:e3000494. Details and caveats: `docs/young_mass_rate_summary.md`.

## Talking points

- Across 8 orders of magnitude in body mass, from the 2 g Etruscan shrew to the 145 t blue whale, offspring output follows one trend.
- A house mouse produces nearly twice its own body mass in offspring each year. A cow produces about 5% of hers.
- On this measure, domestication changed pigs the most.
