# Paper 4: Rambachan-Roth relative-magnitudes intervals for the event studies of H1-H3
# (preregistration/p4_missing_juniors.md section 8; M-bar = 1 primary, 0.5 and 2 reported).
#
# Input: parquet with columns rep, n_pre, b0..b{k-1}, V0..V{k*k-1} (row-major), the event-study
# coefficients (pre periods first, then post periods) and their cluster-robust covariance.
# Target: the average of the post-period coefficients. Output: csv rep, Mbar, lb, ub (C-LF 95%).
# Excluded years (author decision 2026-10-29, before the freeze): n_gap unobserved periods lie
# between the reference period and the first observed post period (ACS 2020-2022: 3; QWI
# 2020Q1-2022Q4: 12). They enter as post periods with coefficient 0, a variance far above every
# estimated one (uninformative, uncorrelated) and weight 0 in the target, so the
# relative-magnitudes bound applies to every elapsed step (2019 -> 2023 is 4 steps, not 1).
# The grid is HonestDiD's default made explicit (+-20 sd of the target); `edge` marks intervals that
# reach it (their true width is then larger than reported).
# Usage: Rscript R/p4_honestdid.R in.parquet out.csv n_pre [Mbar values] [n_gap]
suppressPackageStartupMessages({library(arrow); library(HonestDiD)})
a <- commandArgs(trailingOnly = TRUE)
d <- as.data.frame(read_parquet(a[1]))
npre <- as.integer(a[3])
mbar <- if (length(a) >= 4) as.numeric(strsplit(a[4], ",")[[1]]) else c(0.5, 1, 2)
ngap <- if (length(a) >= 5) as.integer(a[5]) else 0L
k <- sum(grepl("^b[0-9]+$", names(d)))
nobs_post <- k - npre
npost <- nobs_post + ngap
l_vec <- c(rep(0, ngap), rep(1 / nobs_post, nobs_post))
expand <- function(b, V) {
  if (ngap == 0) return(list(b = b, V = V))
  big <- 1e4 * max(diag(V))
  idx <- c(seq_len(npre), npre + ngap + seq_len(nobs_post))
  b2 <- numeric(npre + npost); b2[idx] <- b
  V2 <- diag(big, npre + npost); V2[idx, idx] <- V
  list(b = b2, V = V2)
}
out <- vector("list", nrow(d))
for (i in seq_len(nrow(d))) {
  b <- as.numeric(d[i, paste0("b", 0:(k - 1))])
  V <- matrix(as.numeric(d[i, paste0("V", 0:(k * k - 1))]), k, k, byrow = TRUE)
  V <- (V + t(V)) / 2
  e <- expand(b, V); b <- e$b; V <- e$V
  post <- (npre + 1):(npre + npost)
  sdt <- sqrt(as.numeric(t(l_vec) %*% V[post, post] %*% l_vec))
  glb <- -20 * sdt; gub <- 20 * sdt
  r <- tryCatch(
    createSensitivityResults_relativeMagnitudes(betahat = b, sigma = V, numPrePeriods = npre,
                                                numPostPeriods = npost, l_vec = l_vec,
                                                Mbarvec = mbar, alpha = 0.05,
                                                grid.lb = glb, grid.ub = gub),
    error = function(e) data.frame(lb = NA, ub = NA, Mbar = mbar))
  step <- (gub - glb) / 1000
  edge <- (abs(r$lb - glb) <= step) | (abs(r$ub - gub) <= step)
  out[[i]] <- data.frame(rep = d$rep[i], Mbar = r$Mbar, lb = r$lb, ub = r$ub, edge = edge)
}
write.csv(do.call(rbind, out), a[2], row.names = FALSE)
