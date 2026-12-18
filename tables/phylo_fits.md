Exponent b of Y = a · M^b vs. adult body mass M, with and without accounting for relatedness, on two trees. "taxonomy": built from order/family/genus/species with Grafen's branch lengths, a rough proxy for a phylogeny. "upham2019": the Upham et al. 2019 maximum clade credibility tree (5,911 species, branch lengths in Myr); species not found in it are dropped, so N is a little smaller. Livestock: one tip per species (geometric mean over breeds), on the Upham tree attached as sister to its wild form. OLS/PGLS regress log Y on log M; RMA and phylogenetic RMA are symmetric, like the ODR fits in power_law_fits.md. λ: Pagel's lambda (0 = no phylogenetic signal in the residuals, 1 = Brownian motion on the tree). ± is 1.96 SE. r: correlation, without and with relatedness accounted for. RMA slopes are shown as "–" where |r| < 0.5: RMA is then just the ratio of the two spreads and says nothing about the relationship.

| Trait | Data | Tree | N | OLS | PGLS | PGLS λ | r | RMA | Phylo. r | Phylo. RMA |
|---|---|---|---:|---|---|---:|---:|---:|---:|---:|
| Neonate mass (g) | wild | taxonomy | 1081 | 0.885 ± 0.013 | 0.757 ± 0.025 | 0.95 | +0.97 | 0.913 | +0.85 | 0.860 |
| Neonate mass (g) | wild | upham2019 | 1034 | 0.884 ± 0.014 | 0.743 ± 0.026 | 0.92 | +0.97 | 0.912 | +0.85 | 0.852 |
| Neonate mass (g) | wild + livestock | taxonomy | 1085 | 0.885 ± 0.013 | 0.757 ± 0.025 | 0.95 | +0.97 | 0.913 | +0.85 | 0.860 |
| Neonate mass (g) | wild + livestock | upham2019 | 1038 | 0.885 ± 0.014 | 0.742 ± 0.026 | 0.92 | +0.97 | 0.912 | +0.85 | 0.851 |
| Litter size | wild | taxonomy | 2174 | -0.057 ± 0.008 | -0.009 ± 0.015 | 0.97 | -0.29 | – | -0.00 | – |
| Litter size | wild | upham2019 | 2085 | -0.056 ± 0.008 | -0.012 ± 0.015 | 0.92 | -0.28 | – | -0.01 | – |
| Litter size | wild + livestock | taxonomy | 2178 | -0.056 ± 0.008 | -0.009 ± 0.015 | 0.97 | -0.28 | – | +0.00 | – |
| Litter size | wild + livestock | upham2019 | 2089 | -0.055 ± 0.008 | -0.012 ± 0.015 | 0.92 | -0.28 | – | -0.01 | – |
| Litters per year | wild | taxonomy | 1189 | -0.103 ± 0.010 | -0.090 ± 0.022 | 0.84 | -0.49 | – | -0.18 | – |
| Litters per year | wild | upham2019 | 1141 | -0.102 ± 0.011 | -0.105 ± 0.024 | 0.78 | -0.48 | – | -0.21 | – |
| Litters per year | wild + livestock | taxonomy | 1193 | -0.102 ± 0.010 | -0.090 ± 0.022 | 0.84 | -0.49 | – | -0.18 | – |
| Litters per year | wild + livestock | upham2019 | 1145 | -0.102 ± 0.011 | -0.105 ± 0.024 | 0.78 | -0.48 | – | -0.21 | – |
| Young per year | wild | taxonomy | 1168 | -0.168 ± 0.017 | -0.122 ± 0.027 | 0.89 | -0.49 | – | -0.17 | – |
| Young per year | wild | upham2019 | 1121 | -0.167 ± 0.018 | -0.131 ± 0.030 | 0.87 | -0.48 | – | -0.20 | – |
| Young per year | wild + livestock | taxonomy | 1172 | -0.167 ± 0.017 | -0.122 ± 0.027 | 0.89 | -0.49 | – | -0.17 | – |
| Young per year | wild + livestock | upham2019 | 1125 | -0.166 ± 0.018 | -0.132 ± 0.030 | 0.87 | -0.48 | – | -0.20 | – |
| Young mass rate (g/yr) | wild | taxonomy | 825 | 0.698 ± 0.017 | 0.647 ± 0.034 | 0.89 | +0.94 | 0.743 | +0.76 | 0.849 |
| Young mass rate (g/yr) | wild | upham2019 | 792 | 0.697 ± 0.018 | 0.626 ± 0.036 | 0.85 | +0.94 | 0.743 | +0.73 | 0.848 |
| Young mass rate (g/yr) | wild + livestock | taxonomy | 829 | 0.699 ± 0.017 | 0.648 ± 0.034 | 0.89 | +0.94 | 0.744 | +0.76 | 0.852 |
| Young mass rate (g/yr) | wild + livestock | upham2019 | 796 | 0.699 ± 0.018 | 0.627 ± 0.036 | 0.85 | +0.94 | 0.745 | +0.72 | 0.851 |
