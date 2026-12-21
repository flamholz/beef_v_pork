# Caption: offspring output vs. litter size

Figure: `figures/fecundity_genus_litter_deviation_talk.png` (PDF: `figures/fecundity_genus_litter_deviation_talk.pdf`), 2.8 × 2.8 in.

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
