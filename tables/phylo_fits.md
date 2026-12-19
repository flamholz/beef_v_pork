Exponent b of Y = a · M^b vs. adult body mass M, with and without accounting for relatedness, on the Upham et al. 2019 maximum clade credibility tree (5,911 species, branch lengths in Myr); species not found in it are dropped. Livestock: one tip per species (geometric mean over breeds), attached as sister to its wild form. OLS/PGLS regress log Y on log M; RMA and phylogenetic RMA are symmetric, like the ODR fits in power_law_fits.md. λ: Pagel's lambda (0 = no phylogenetic signal in the residuals, 1 = Brownian motion on the tree). ± is 1.96 SE. r: correlation, without and with relatedness accounted for. RMA slopes are shown as "–" where |r| < 0.5: RMA is then just the ratio of the two spreads and says nothing about the relationship.

| Trait | Data | Tree | N | OLS | PGLS | PGLS λ | r | RMA | Phylo. r | Phylo. RMA |
|---|---|---|---:|---|---|---:|---:|---:|---:|---:|
| Neonate mass (g) | wild | upham2019 | 749 | 0.944 ± 0.016 | 0.736 ± 0.029 | 0.94 | +0.97 | 0.970 | +0.86 | 0.831 |
| Neonate mass (g) | wild + livestock | upham2019 | 753 | 0.944 ± 0.016 | 0.737 ± 0.029 | 0.94 | +0.97 | 0.969 | +0.86 | 0.831 |
| Litter size | wild | upham2019 | 1173 | -0.130 ± 0.009 | -0.021 ± 0.019 | 0.94 | -0.66 | -0.197 | -0.04 | – |
| Litter size | wild + livestock | upham2019 | 1177 | -0.129 ± 0.009 | -0.021 ± 0.019 | 0.94 | -0.65 | -0.197 | -0.04 | – |
| Litters per year | wild | upham2019 | 659 | -0.127 ± 0.012 | -0.103 ± 0.025 | 0.88 | -0.64 | -0.198 | -0.26 | – |
| Litters per year | wild + livestock | upham2019 | 663 | -0.126 ± 0.012 | -0.102 ± 0.025 | 0.88 | -0.64 | -0.197 | -0.26 | – |
| Young per year | wild | upham2019 | 640 | -0.268 ± 0.017 | -0.136 ± 0.034 | 0.92 | -0.77 | -0.347 | -0.23 | – |
| Young per year | wild + livestock | upham2019 | 644 | -0.266 ± 0.017 | -0.136 ± 0.035 | 0.92 | -0.77 | -0.346 | -0.23 | – |
| Young mass rate (g/yr) | wild | upham2019 | 491 | 0.684 ± 0.022 | 0.617 ± 0.040 | 0.90 | +0.94 | 0.726 | +0.78 | 0.780 |
| Young mass rate (g/yr) | wild + livestock | upham2019 | 495 | 0.686 ± 0.022 | 0.617 ± 0.040 | 0.89 | +0.94 | 0.729 | +0.78 | 0.784 |
