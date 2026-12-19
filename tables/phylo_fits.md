Exponent b of Y = a · M^b vs. adult body mass M, with and without accounting for relatedness, on two trees. "taxonomy": built from order/family/genus/species with Grafen's branch lengths, a rough proxy for a phylogeny. "upham2019": the Upham et al. 2019 maximum clade credibility tree (5,911 species, branch lengths in Myr); species not found in it are dropped, so N is a little smaller. Livestock: one tip per species (geometric mean over breeds), on the Upham tree attached as sister to its wild form. OLS/PGLS regress log Y on log M; RMA and phylogenetic RMA are symmetric, like the ODR fits in power_law_fits.md. λ: Pagel's lambda (0 = no phylogenetic signal in the residuals, 1 = Brownian motion on the tree). ± is 1.96 SE. r: correlation, without and with relatedness accounted for. RMA slopes are shown as "–" where |r| < 0.5: RMA is then just the ratio of the two spreads and says nothing about the relationship.

| Trait | Data | Tree | N | OLS | PGLS | PGLS λ | r | RMA | Phylo. r | Phylo. RMA |
|---|---|---|---:|---|---|---:|---:|---:|---:|---:|
| Neonate mass (g) | wild | taxonomy | 1098 | 0.884 ± 0.013 | 0.755 ± 0.025 | 0.95 | +0.97 | 0.912 | +0.85 | 0.858 |
| Neonate mass (g) | wild | upham2019 | 1049 | 0.884 ± 0.014 | 0.739 ± 0.026 | 0.93 | +0.97 | 0.912 | +0.85 | 0.849 |
| Neonate mass (g) | wild + livestock | taxonomy | 1102 | 0.884 ± 0.013 | 0.754 ± 0.025 | 0.95 | +0.97 | 0.912 | +0.85 | 0.858 |
| Neonate mass (g) | wild + livestock | upham2019 | 1053 | 0.884 ± 0.014 | 0.739 ± 0.026 | 0.93 | +0.97 | 0.912 | +0.85 | 0.848 |
| Litter size | wild | taxonomy | 2198 | -0.057 ± 0.008 | -0.008 ± 0.015 | 0.97 | -0.29 | – | +0.00 | – |
| Litter size | wild | upham2019 | 2105 | -0.056 ± 0.008 | -0.011 ± 0.015 | 0.92 | -0.28 | – | -0.01 | – |
| Litter size | wild + livestock | taxonomy | 2202 | -0.057 ± 0.008 | -0.008 ± 0.015 | 0.97 | -0.29 | – | +0.00 | – |
| Litter size | wild + livestock | upham2019 | 2109 | -0.055 ± 0.008 | -0.011 ± 0.015 | 0.92 | -0.28 | – | -0.01 | – |
| Litters per year | wild | taxonomy | 1208 | -0.104 ± 0.010 | -0.091 ± 0.022 | 0.84 | -0.49 | – | -0.18 | – |
| Litters per year | wild | upham2019 | 1157 | -0.103 ± 0.011 | -0.105 ± 0.024 | 0.79 | -0.49 | – | -0.21 | – |
| Litters per year | wild + livestock | taxonomy | 1212 | -0.103 ± 0.010 | -0.091 ± 0.021 | 0.84 | -0.49 | – | -0.18 | – |
| Litters per year | wild + livestock | upham2019 | 1161 | -0.102 ± 0.011 | -0.105 ± 0.024 | 0.79 | -0.49 | – | -0.21 | – |
| Young per year | wild | taxonomy | 1188 | -0.169 ± 0.017 | -0.125 ± 0.027 | 0.89 | -0.49 | – | -0.18 | – |
| Young per year | wild | upham2019 | 1138 | -0.168 ± 0.017 | -0.130 ± 0.030 | 0.88 | -0.49 | – | -0.19 | – |
| Young per year | wild + livestock | taxonomy | 1192 | -0.168 ± 0.017 | -0.124 ± 0.027 | 0.89 | -0.49 | – | -0.18 | – |
| Young per year | wild + livestock | upham2019 | 1142 | -0.167 ± 0.017 | -0.130 ± 0.030 | 0.88 | -0.49 | – | -0.19 | – |
| Young mass rate (g/yr) | wild | taxonomy | 841 | 0.698 ± 0.017 | 0.646 ± 0.034 | 0.89 | +0.94 | 0.743 | +0.76 | 0.846 |
| Young mass rate (g/yr) | wild | upham2019 | 806 | 0.698 ± 0.018 | 0.624 ± 0.036 | 0.86 | +0.94 | 0.744 | +0.73 | 0.846 |
| Young mass rate (g/yr) | wild + livestock | taxonomy | 845 | 0.700 ± 0.017 | 0.646 ± 0.034 | 0.89 | +0.94 | 0.745 | +0.76 | 0.849 |
| Young mass rate (g/yr) | wild + livestock | upham2019 | 810 | 0.700 ± 0.018 | 0.625 ± 0.036 | 0.86 | +0.94 | 0.745 | +0.72 | 0.849 |
