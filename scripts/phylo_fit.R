#!/usr/bin/env Rscript
# Power-law fits of each trait vs. adult mass, with and without a
# taxonomy-based phylogeny.
#
# Usage: Rscript scripts/phylo_fit.R tips.csv traits(comma-separated) out.csv
#
# tips.csv: one row per tip with columns tip, order, family, genus, source
# ("wild" or "livestock"), adult_mass_g and the traits.
#
# For each trait and data subset, fits log(trait) ~ log(adult mass) four ways
# on the same tips:
#   OLS            ordinary least squares, ignoring relatedness
#   PGLS           phylogenetic least squares, Pagel's lambda estimated (phylolm)
#   RMA            reduced major axis, ignoring relatedness
#   phylo. RMA     phylogenetic RMA, lambda estimated (phytools::phyl.RMA)
# The tree is built from order/family/genus/tip, with Grafen's branch lengths
# (each node's height = number of tips below it - 1, scaled to total height 1).

suppressMessages({
  library(ape)
  library(phylolm)
  library(phytools)
})

args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 3)
tips <- read.csv(args[1], stringsAsFactors = FALSE, check.names = FALSE)
traits <- strsplit(args[2], ",")[[1]]
out_path <- args[3]

clean <- function(x) gsub("[^A-Za-z0-9]+", "_", x)

taxonomy_tree <- function(d) {
  # Prefix each level with its parent so names are unique across the tree
  # (e.g. a genus name used in two families).
  tax <- data.frame(
    order = clean(d$order),
    family = paste(clean(d$order), clean(d$family), sep = "."),
    genus = paste(clean(d$family), clean(d$genus), sep = "."),
    tip = d$label,
    stringsAsFactors = TRUE
  )
  tree <- as.phylo(~ order / family / genus / tip, data = tax)
  compute.brlen(tree, method = "Grafen")
}

fit_one <- function(d) {
  d$label <- clean(d$tip)
  stopifnot(!anyDuplicated(d$label))
  d$lx <- log(d$adult_mass_g)
  d$ly <- log(d$y)
  rownames(d) <- d$label
  tree <- taxonomy_tree(d)

  ols <- summary(lm(ly ~ lx, data = d))$coefficients
  r <- cor(d$lx, d$ly)
  rma <- sign(r) * sd(d$ly) / sd(d$lx)

  pgls <- phylolm(ly ~ lx, data = d, phy = tree, model = "lambda")
  pgls_coef <- summary(pgls)$coefficients

  x <- setNames(d$lx, d$label)
  y <- setNames(d$ly, d$label)
  # phyl.RMA also tests slope == h0 (default 1) and warns when the slope is
  # negative; we don't use that test, so drop only that warning.
  prma <- withCallingHandlers(
    phyl.RMA(x, y, tree, method = "lambda"),
    warning = function(w) {
      if (grepl("hypothesis test invalid", conditionMessage(w))) invokeRestart("muffleWarning")
    })

  data.frame(
    n = nrow(d), r = r,
    ols_slope = ols["lx", "Estimate"], ols_se = ols["lx", "Std. Error"],
    pgls_slope = pgls_coef["lx", "Estimate"], pgls_se = pgls_coef["lx", "StdErr"],
    pgls_lambda = pgls$optpar,
    rma_slope = rma,
    prma_slope = unname(prma$RMA.beta[2]), prma_lambda = unname(prma$lambda),
    # correlation of the traits' evolutionary changes, i.e. after accounting
    # for relatedness; the RMA slope is the OLS-type slope divided by this
    prma_r = prma$V[1, 2] / sqrt(prma$V[1, 1] * prma$V[2, 2])
  )
}

subsets <- list(
  "wild" = tips$source == "wild",
  "wild + livestock" = rep(TRUE, nrow(tips))
)

rows <- list()
for (trait in traits) {
  for (subset in names(subsets)) {
    d <- tips[subsets[[subset]], c("tip", "order", "family", "genus", "adult_mass_g", trait)]
    names(d)[6] <- "y"
    d <- d[is.finite(d$adult_mass_g) & is.finite(d$y) & d$adult_mass_g > 0 & d$y > 0, ]
    t0 <- Sys.time()
    res <- fit_one(d)
    message(sprintf("%-26s %-17s n=%4d  OLS %.3f  PGLS %.3f (lambda %.2f)  RMA %.3f  pRMA %.3f (r %.2f)  [%.0fs]",
                    trait, subset, res$n, res$ols_slope, res$pgls_slope, res$pgls_lambda,
                    res$rma_slope, res$prma_slope, res$prma_r,
                    as.numeric(difftime(Sys.time(), t0, units = "secs"))))
    rows[[length(rows) + 1]] <- cbind(data.frame(trait = trait, subset = subset), res)
  }
}
write.csv(do.call(rbind, rows), out_path, row.names = FALSE)
