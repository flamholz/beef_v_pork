#!/usr/bin/env Rscript
# Power-law fits of each trait vs. adult mass, with and without a
# taxonomy-based phylogeny.
#
# Usage: Rscript scripts/phylo_fit.R tips.csv traits(comma-separated) out.csv \
#            [tree.tre domestication_myr]
#
# tips.csv: one row per tip with columns tip, order, family, genus, source
# ("wild" or "livestock"), adult_mass_g and the traits. With a tree file, also
# tree_tip (the tree's tip label) and domestic (TRUE for livestock); domestic
# tips are attached as sister to their wild form's tip, domestication_myr ago.
# Without a tree file, a tree is built from the taxonomy (see below).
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
stopifnot(length(args) %in% c(3, 5))
tips <- read.csv(args[1], stringsAsFactors = FALSE, check.names = FALSE)
traits <- strsplit(args[2], ",")[[1]]
out_path <- args[3]
published_tree <- NULL
if (length(args) == 5) {
  published_tree <- read.nexus(args[4])
  domestication_myr <- as.numeric(args[5])
  stopifnot(is.ultrametric(published_tree, tol = 1e-6))
}
tree_name <- if (is.null(published_tree)) "taxonomy" else "upham2019"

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

published_subtree <- function(d) {
  # Attach each domestic tip next to its wild form, then keep only our tips.
  tree <- published_tree
  for (i in which(d$domestic)) {
    wild <- d$tree_tip[i]
    stopifnot(wild %in% tree$tip.label)
    tree <- bind.tip(tree, d$label[i], edge.length = domestication_myr,
                     where = which(tree$tip.label == wild), position = domestication_myr)
  }
  stopifnot(all(d$label %in% tree$tip.label))
  keep.tip(tree, d$label)
}

fit_one <- function(d) {
  if (is.null(published_tree)) {
    d$label <- clean(d$tip)
  } else {
    d$domestic <- as.logical(d$domestic)
    d$label <- ifelse(d$domestic, paste0(d$tree_tip, "_domestic"), d$tree_tip)
  }
  stopifnot(!anyDuplicated(d$label))
  d$lx <- log(d$adult_mass_g)
  d$ly <- log(d$y)
  rownames(d) <- d$label
  tree <- if (is.null(published_tree)) taxonomy_tree(d) else published_subtree(d)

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

  # Intercepts are log(prefactor) at adult mass 1 g. RMA lines pass through
  # the means; phyl.RMA reports its own intercept.
  data.frame(
    n = nrow(d), r = r,
    ols_slope = ols["lx", "Estimate"], ols_se = ols["lx", "Std. Error"],
    ols_intercept = ols["(Intercept)", "Estimate"],
    ols_intercept_se = ols["(Intercept)", "Std. Error"],
    pgls_slope = pgls_coef["lx", "Estimate"], pgls_se = pgls_coef["lx", "StdErr"],
    pgls_intercept = pgls_coef["(Intercept)", "Estimate"],
    pgls_intercept_se = pgls_coef["(Intercept)", "StdErr"],
    pgls_lambda = pgls$optpar,
    rma_slope = rma, rma_intercept = mean(d$ly) - rma * mean(d$lx),
    prma_slope = unname(prma$RMA.beta[2]), prma_intercept = unname(prma$RMA.beta[1]),
    prma_lambda = unname(prma$lambda),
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
    cols <- c("tip", "order", "family", "genus", "adult_mass_g",
              if (!is.null(published_tree)) c("tree_tip", "domestic"))
    d <- tips[subsets[[subset]], c(cols, trait)]
    names(d)[ncol(d)] <- "y"
    d <- d[is.finite(d$adult_mass_g) & is.finite(d$y) & d$adult_mass_g > 0 & d$y > 0, ]
    t0 <- Sys.time()
    res <- fit_one(d)
    message(sprintf("%-9s %-26s %-17s n=%4d  OLS %.3f  PGLS %.3f (lambda %.2f)  RMA %.3f  pRMA %.3f (r %.2f)  [%.0fs]",
                    tree_name, trait, subset, res$n, res$ols_slope, res$pgls_slope, res$pgls_lambda,
                    res$rma_slope, res$prma_slope, res$prma_r,
                    as.numeric(difftime(Sys.time(), t0, units = "secs"))))
    rows[[length(rows) + 1]] <- cbind(data.frame(trait = trait, subset = subset, tree = tree_name), res)
  }
}
write.csv(do.call(rbind, rows), out_path, row.names = FALSE)
