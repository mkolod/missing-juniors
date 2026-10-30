# Paper 4: Rambachan-Roth relative-magnitudes intervals for the event studies of H1-H3
# (preregistration/p4_missing_juniors.md section 8; M-bar = 1 primary, 0.5 and 2 reported).
#
# Input: parquet with columns rep, n_pre, b0..b{k-1}, V0..V{k*k-1} (row-major), the event-study
# coefficients (pre periods first, then post periods) and their cluster-robust covariance.
# Target: the average of the post-period coefficients. Output: csv rep, Mbar, lb, ub (C-LF 95%).
# Usage: Rscript R/p4_honestdid.R in.parquet out.csv n_pre [Mbar values, comma-separated]
suppressPackageStartupMessages({library(arrow); library(HonestDiD)})
a <- commandArgs(trailingOnly = TRUE)
d <- as.data.frame(read_parquet(a[1]))
npre <- as.integer(a[3])
mbar <- if (length(a) >= 4) as.numeric(strsplit(a[4], ",")[[1]]) else c(0.5, 1, 2)
k <- sum(grepl("^b[0-9]+$", names(d)))
npost <- k - npre
l_vec <- rep(1 / npost, npost)
out <- vector("list", nrow(d))
for (i in seq_len(nrow(d))) {
  b <- as.numeric(d[i, paste0("b", 0:(k - 1))])
  V <- matrix(as.numeric(d[i, paste0("V", 0:(k * k - 1))]), k, k, byrow = TRUE)
  V <- (V + t(V)) / 2
  r <- tryCatch(
    createSensitivityResults_relativeMagnitudes(betahat = b, sigma = V, numPrePeriods = npre,
                                                numPostPeriods = npost, l_vec = l_vec,
                                                Mbarvec = mbar, alpha = 0.05),
    error = function(e) data.frame(lb = NA, ub = NA, Mbar = mbar))
  out[[i]] <- data.frame(rep = d$rep[i], Mbar = r$Mbar, lb = r$lb, ub = r$ub)
}
write.csv(do.call(rbind, out), a[2], row.names = FALSE)
