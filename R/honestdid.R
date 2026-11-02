# Paper 4: Rambachan-Roth relative-magnitudes intervals for the event studies of H1-H3
# (preregistration/p4_missing_juniors.md section 8; M-bar = 1 primary, 0.5 and 2 reported).
#
# Input: parquet with columns rep, n_pre, b0..b{k-1}, V0..V{k*k-1} (row-major), the event-study
# coefficients (pre periods first, then post periods) and their cluster-robust covariance.
# Target: the average of the observed post-period coefficients (or weights in columns l0.., used
# for the annual H1 event study, author decision 2026-11-02). Output: csv rep, Mbar, lb, ub,
# edge (C-LF 95%).
#
# The excluded years (ACS 2020-2022: n_gap = 3; QWI 2020Q1-2022Q4: n_gap = 12) lie between the
# reference period and the first observed post period. Three treatments (`mode`):
#   inflate  the first dry run (author decision 2026-10-29): n_gap inserted post periods with
#            coefficient 0, variance 1e4 x the largest estimated one, uncorrelated, weight 0 in the
#            target. Found unbounded within the grid in 97-100% of replications (dry run
#            2026-11-01).
#   zero     author decision 2026-11-01, variant (a): the same inserted periods without the
#            variance inflation. They enter with coefficient 0 and variance 0; HonestDiD's free
#            post-period nuisance parameters tau absorb them, so the trend delta in each gap
#            period is constrained only by the relative-magnitudes restriction (delta = -tau, free
#            except for |delta_{t+1} - delta_t| <= Mbar x max pre step).
#   step     author decision 2026-11-01, variant (b): no inserted periods; the 2019 -> first post
#            step is one step whose bound is Mbar x (n_gap + 1) (elapsed steps), every later post
#            step keeps Mbar. HonestDiD has one Mbar for every step, so the constraint matrix is
#            built here (rm_A_vec, HonestDiD:::.create_A_RM with a per-step Mbar) and passed to
#            HonestDiD's own C-LF routines exactly as computeConditionalCS_DeltaRM does. With
#            equal bounds it reproduces HonestDiD (tests/crosscheck/test_p4_fixest.py).
# The grid is HonestDiD's default made explicit (+-20 sd of the target); `edge` marks intervals
# that reach it (their true width is then larger than reported).
# Usage: Rscript R/p4_honestdid.R in.parquet out.csv n_pre [Mbar values] [n_gap] [mode] [grid]
#        (mode "step0": step with the first bound NOT scaled, i.e. HonestDiD's own RM through
#        rm_A_vec; used only by the cross-check)
suppressPackageStartupMessages({library(arrow); library(HonestDiD)})
H <- asNamespace("HonestDiD")

# HonestDiD:::.create_A_RM (0.2.8) with a vector of post-step bounds mbar_post (length n_post).
rm_A_vec <- function(npre, npost, mbar_post, s, max_positive = TRUE) {
  n <- npre + npost
  Atilde <- matrix(0, n, n + 1)
  for (r in 1:n) Atilde[r, r:(r + 1)] <- c(-1, 1)
  v <- matrix(0, 1, n + 1)
  v[(npre + s):(npre + 1 + s)] <- c(-1, 1)
  if (!max_positive) v <- -v
  A_UB <- rbind(pracma::repmat(v, n = npre, m = 1),
                do.call(rbind, lapply(mbar_post, function(m) m * v)))
  A <- rbind(Atilde - A_UB, -Atilde - A_UB)
  A <- A[apply(A, 1, function(x) sum(x * x)) > 1e-10, , drop = FALSE]
  A[, -(npre + 1), drop = FALSE]
}

# computeConditionalCS_DeltaRM (C-LF, postPeriodMomentsOnly = TRUE) with per-step bounds.
rm_cs_vec <- function(b, V, npre, npost, l_vec, mbar_post, alpha, grid.lb, grid.ub,
                      gridPoints = 1000, seed = 0) {
  acc <- rep(0, gridPoints)
  for (s in (-(npre - 1)):0) {
    for (mp in c(TRUE, FALSE)) {
      A <- rm_A_vec(npre, npost, mbar_post, s, mp)
      d <- rep(0, nrow(A))
      hl <- list(hybrid_kappa = alpha / 10)
      if (npost > 1) {
        rows <- which(rowSums(A[, (npre + 1):ncol(A), drop = FALSE] != 0) > 0)
        ci <- H$.ARP_computeCI(betahat = b, sigma = V, numPrePeriods = npre,
                               numPostPeriods = npost, A = A, d = d, l_vec = l_vec,
                               alpha = alpha, hybrid_flag = "LF", hybrid_list = hl,
                               returnLength = FALSE, grid.lb = grid.lb, grid.ub = grid.ub,
                               gridPoints = gridPoints, rowsForARP = rows)
      } else {
        rows <- which(A[, ncol(A)] != 0)
        A <- A[rows, , drop = FALSE]; d <- d[rows]
        hl$lf_cv <- H$.compute_least_favorable_cv(X_T = NULL, sigma = A %*% V %*% t(A),
                                                  hybrid_kappa = alpha / 10, seed = seed)
        ci <- H$.APR_computeCI_NoNuis(betahat = b, sigma = V, A = A, d = d,
                                      numPrePeriods = npre, numPostPeriods = npost,
                                      l_vec = l_vec, alpha = alpha, returnLength = FALSE,
                                      hybrid_flag = "LF", hybrid_list = hl, grid.ub = grid.ub,
                                      grid.lb = grid.lb, gridPoints = gridPoints)
      }
      acc <- pmax(acc, ci$accept)
    }
  }
  grid <- seq(grid.lb, grid.ub, length.out = gridPoints)
  if (!any(acc == 1)) return(c(NA, NA))
  c(min(grid[acc == 1]), max(grid[acc == 1]))
}

a <- commandArgs(trailingOnly = TRUE)
d <- as.data.frame(read_parquet(a[1]))
npre <- as.integer(a[3])
mbar <- if (length(a) >= 4) as.numeric(strsplit(a[4], ",")[[1]]) else c(0.5, 1, 2)
ngap <- if (length(a) >= 5) as.integer(a[5]) else 0L
mode <- if (length(a) >= 6) a[6] else "inflate"
grid <- if (length(a) >= 7) a[7] else "default"
stopifnot(mode %in% c("inflate", "zero", "step", "step0"), grid %in% c("default", "wide"))
k <- sum(grepl("^b[0-9]+$", names(d)))
nobs_post <- k - npre
ins <- if (mode %in% c("step", "step0")) 0L else ngap          # inserted periods
npost <- nobs_post + ins
lo <- if (all(paste0("l", 0:(nobs_post - 1)) %in% names(d))) {
  as.numeric(d[1, paste0("l", 0:(nobs_post - 1))])            # target weights (annual H1)
} else rep(1 / nobs_post, nobs_post)
l_vec <- c(rep(0, ins), lo)
expand <- function(b, V) {
  if (ins == 0) return(list(b = b, V = V))
  big <- if (mode == "inflate") 1e4 * max(diag(V)) else 0
  idx <- c(seq_len(npre), npre + ins + seq_len(nobs_post))
  b2 <- numeric(npre + npost); b2[idx] <- b
  V2 <- diag(big, npre + npost); V2[idx, idx] <- V
  list(b = b2, V = V2)
}
out <- vector("list", nrow(d))
for (i in seq_len(nrow(d))) {
  b <- as.numeric(d[i, paste0("b", 0:(k - 1))])
  V <- matrix(as.numeric(d[i, paste0("V", 0:(k * k - 1))]), k, k, byrow = TRUE)
  V <- (V + t(V)) / 2
  b0 <- b; V0 <- V
  e <- expand(b, V); b <- e$b; V <- e$V
  post <- (npre + 1):(npre + npost)
  sdt <- sqrt(as.numeric(t(l_vec) %*% V[post, post] %*% l_vec))
  glb <- -20 * sdt; gub <- 20 * sdt
  if (grid == "wide") {
    # Wide grid (author decisions 2026-11-01, pre-set before the comparison): HonestDiD's default
    # +-20 sd of the target always covers 0 but not the relative-magnitudes identified set, which
    # with the gap spans avg(beta_post) +- Mbar x K x (max pre step), K = the average number of
    # elapsed steps to the observed post periods (n_gap + (n_obs_post + 1) / 2). The grid is the
    # union of the default grid and centre +- (max Mbar x K x (max |pre step| + 3 x the largest
    # sd of a pre step) + 20 sd), centre = the average observed post coefficient. Same grid for
    # every mode, 1000 points.
    bo <- b0[(npre + 1):k]; Vo <- V0
    # steps b_{j+1} - b_j for j = 1..npre-1 and 0 - b_npre (last pre -> reference)
    Dm <- matrix(0, npre, npre)
    for (j in seq_len(npre - 1)) Dm[j, j:(j + 1)] <- c(-1, 1)
    Dm[npre, npre] <- -1
    st <- as.numeric(Dm %*% b0[1:npre])
    sst <- sqrt(pmax(diag(Dm %*% Vo[1:npre, 1:npre] %*% t(Dm)), 0))
    K <- ngap + sum(lo * seq_len(nobs_post))       # = n_gap + (n_post + 1) / 2, equal weights
    cen <- sum(lo * bo)
    hw <- max(mbar) * K * (max(abs(st)) + 3 * max(sst)) + 20 * sdt
    glb <- min(glb, cen - hw); gub <- max(gub, cen + hw)
  }
  if (mode %in% c("step", "step0")) {
    first <- if (mode == "step") ngap + 1 else 1
    r <- do.call(rbind, lapply(mbar, function(m) {
      mp <- c(m * first, rep(m, npost - 1))
      ci <- tryCatch(suppressWarnings(rm_cs_vec(b, V, npre, npost, l_vec, mp, 0.05, glb, gub)),
                     error = function(e) c(NA, NA))
      data.frame(lb = ci[1], ub = ci[2], Mbar = m)
    }))
  } else {
    r <- tryCatch(
      createSensitivityResults_relativeMagnitudes(
        betahat = b, sigma = V, numPrePeriods = npre, numPostPeriods = npost, l_vec = l_vec,
        Mbarvec = mbar, alpha = 0.05, grid.lb = glb, grid.ub = gub),
      error = function(e) data.frame(lb = NA, ub = NA, Mbar = mbar))
  }
  step <- (gub - glb) / 1000
  edge <- (abs(r$lb - glb) <= step) | (abs(r$ub - gub) <= step)
  out[[i]] <- data.frame(rep = d$rep[i], Mbar = r$Mbar, lb = r$lb, ub = r$ub, edge = edge)
}
write.csv(do.call(rbind, out), a[2], row.names = FALSE)
