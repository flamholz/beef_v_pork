#!/usr/bin/env Rscript
# Bootstrap of the phylogenetic RMA fit of one trait vs. adult mass, wild
# species only, on the Upham et al. 2019 tree.
#
# Usage: Rscript scripts/phylo_boot.R tips.csv trait out.csv tree.tre \
#            n_draws seed duplicate_myr cores
#
# Each draw resamples the wild tips with replacement. A tip drawn k > 1 times
# gets k - 1 copies attached as sisters, duplicate_myr ago, so every copy is a
# distinct tip of an ultrametric tree. phytools::phyl.RMA is refit on each draw
# with Pagel's lambda fixed at its full-data estimate: duplicated tips have
# identical values a hair apart, which would otherwise drive the estimate of
# lambda to 1. Output: one row per draw, with slope and intercept of
# log(trait) = intercept + slope * log(adult_mass_g) (natural logs).

suppressMessages({
  library(ape)
  library(phytools)
  library(parallel)
})

args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 8)
tips <- read.csv(args[1], stringsAsFactors = FALSE, check.names = FALSE)
trait <- args[2]
out_path <- args[3]
published_tree <- read.nexus(args[4])
n_draws <- as.integer(args[5])
seed <- as.integer(args[6])
duplicate_myr <- as.numeric(args[7])
cores <- as.integer(args[8])

d <- tips[tips$source == "wild", c("tree_tip", "adult_mass_g", trait)]
names(d)[3] <- "y"
d <- d[is.finite(d$adult_mass_g) & is.finite(d$y) & d$adult_mass_g > 0 & d$y > 0, ]
stopifnot(!anyDuplicated(d$tree_tip), all(d$tree_tip %in% published_tree$tip.label))
tree <- keep.tip(published_tree, d$tree_tip)
lx <- setNames(log(d$adult_mass_g), d$tree_tip)
ly <- setNames(log(d$y), d$tree_tip)
n <- nrow(d)

quiet_rma <- function(x, y, t, ...) withCallingHandlers(
  phyl.RMA(x, y, t, method = "lambda", ...),
  warning = function(w) {
    if (grepl("hypothesis test invalid", conditionMessage(w))) invokeRestart("muffleWarning")
  })
full <- quiet_rma(lx, ly, tree)
lambda_full <- unname(full$lambda)

one_draw <- function(i) {
  # Per-draw seed, so results don't depend on the number of cores.
  set.seed(seed * 100003 + i)
  pick <- sample(d$tree_tip, n, replace = TRUE)
  copy <- ave(seq_along(pick), pick, FUN = seq_along)   # 1st, 2nd, ... draw of a tip
  label <- ifelse(copy == 1, pick, paste0(pick, "__", copy))
  t <- keep.tip(tree, unique(pick))
  for (j in which(copy > 1)) {
    t <- bind.tip(t, label[j], edge.length = duplicate_myr,
                  where = which(t$tip.label == pick[j]), position = duplicate_myr)
  }
  x <- setNames(lx[pick], label)
  y <- setNames(ly[pick], label)
  fit <- quiet_rma(x, y, t, lambda = lambda_full, fixed = TRUE)
  data.frame(draw = i, slope = unname(fit$RMA.beta[2]), intercept = unname(fit$RMA.beta[1]))
}

t0 <- Sys.time()
rows <- mclapply(seq_len(n_draws), one_draw, mc.cores = cores)
bad <- vapply(rows, inherits, logical(1), "try-error")
if (any(bad)) stop(sprintf("%d draws failed: %s", sum(bad), as.character(rows[[which(bad)[1]]])))
out <- cbind(data.frame(trait = trait, subset = "wild", tree = "upham2019",
                        lambda_fixed = lambda_full), do.call(rbind, rows))
write.csv(out, out_path, row.names = FALSE)
q <- quantile(out$slope, c(0.025, 0.975))
message(sprintf("phylo. RMA bootstrap %s: n=%d tips, lambda %.3f, full slope %.3f, %d draws, median %.3f, 95%% [%.3f, %.3f]  [%.0fs]",
                trait, n, lambda_full, full$RMA.beta[2], n_draws, median(out$slope), q[1], q[2],
                as.numeric(difftime(Sys.time(), t0, units = "secs"))))
