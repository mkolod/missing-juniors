# Paper 4 v9.2 figures (docs/decisions.md 2026-11-17): the headline under four uncertainty
# calculations, the all-years employment path with occupation and major-group CR1 intervals, the
# accounting split under both bootstraps, and the joint bootstrap draws. Presentation only; reads the
# tidy files that paper/make_tables.py writes to figures/data/ and the stored draws.
# Usage (repo root): Rscript papers/p4_missing_juniors/analysis/figures/make_v92_figures.R
source("R/figures/theme_ailabor.R")
suppressPackageStartupMessages(library(patchwork))
pp <- "papers/p4_missing_juniors"
out <- file.path(pp, "figures")
rd <- function(f) utils::read.csv(f, check.names = FALSE, encoding = "UTF-8")
blue <- AIL_OKABE_ITO[["blue"]]
verm <- AIL_OKABE_ITO[["vermillion"]]
green <- AIL_OKABE_ITO[["green"]]
num <- function(x, d = 2) sub("^-", "−", formatC(x, format = "f", digits = d))
# Log-scale axes are labelled in percent, 100(exp(x) - 1), at round percent values (author decision 2026-11-22);
# the plotted geometry is unchanged.
pc_breaks <- function(lim) log1p(pretty(100 * expm1(lim)) / 100)
pc_lab <- function(x) sub("^-", "−", format(round(100 * expm1(x), 1), trim = TRUE))
ink_mix <- function(mode, w) ail_mix(ail_mode(mode)$ink, ail_mode(mode)$paper, w)
isref <- function(x) x %in% c("True", "TRUE", TRUE)
CHATGPT <- 2022 + 333 / 365

# ---- headline under four uncertainty calculations ----------------------------------------------
inf <- rd(file.path(out, "data/p4_inference.csv"))
inf$row <- rev(seq_len(nrow(inf)))
inf$grp <- ifelse(grepl("^Occupations", inf$procedure), "occ", "mg")
fig_inf <- function(mode) {
  ggplot() +
    geom_vline(xintercept = 0, colour = ink_mix(mode, 0.5), linewidth = 0.3) +
    ail_pointintervals(inf[inf$grp == "occ", ], blue, mode, x = "row", horizontal = TRUE, levels = c(0.9, 0.95)) +
    ail_pointintervals(inf[inf$grp == "mg", ], verm, mode, x = "row", horizontal = TRUE, levels = c(0.9, 0.95)) +
    scale_y_continuous(breaks = inf$row, labels = inf$procedure, expand = expansion(add = 0.6)) +
    scale_x_continuous(breaks = pc_breaks, labels = pc_lab) +
    labs(title = "Same estimate, four uncertainty calculations",
         subtitle = "Junior employment gradient, percent per sd of exposure (ACS 2015–19 vs 2023–24)",
         x = "percent per sd", y = NULL,
         caption = paste("Intervals 90% (thick) and 95% (thin). Blue: clusters = 475 occupations; vermillion: clusters = 22 SOC major groups",
                         "(post-freeze). Test of record: restricted wild score bootstrap with inverted intervals.", sep = "\n")) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
}
ail_save(fig_inf, "p4_inference", out, height = 2.8)

# ---- all-years employment path: occupation (thick) and major-group (thin) 95% CR1 ---------------
tm <- rd(file.path(out, "data/p4_timing_v92.csv"))
tm$reference <- isref(tm$reference)
oc <- tm[tm$clusters == "occupations" & !tm$reference, ]
mg <- tm[tm$clusters == "major groups" & !tm$reference, ]
fig_t <- function(mode) {
  col <- ail_col(blue, mode)
  ggplot() +
    annotate("rect", xmin = 2019.5, xmax = 2020.5, ymin = -Inf, ymax = Inf, fill = ink_mix(mode, 0.05)) +
    annotate("text", x = 2020, y = 0.03, label = "no 2020\nfile", size = 8, size.unit = "pt",
             family = ail_font(), colour = ink_mix(mode, 0.6)) +
    geom_hline(yintercept = 0, colour = ink_mix(mode, 0.5), linewidth = 0.3) +
    geom_vline(xintercept = CHATGPT, colour = ink_mix(mode, 0.6), linewidth = 0.3, linetype = "22") +
    geom_linerange(data = mg, aes(x = year, ymin = `lower_0.95`, ymax = `upper_0.95`),
                   colour = ail_mix(col, ail_mode(mode)$paper, 0.45), linewidth = ail_lw(0.7)) +
    geom_linerange(data = oc, aes(x = year, ymin = `lower_0.95`, ymax = `upper_0.95`),
                   colour = ail_mix(col, ail_mode(mode)$paper, 0.8), linewidth = ail_lw(1.8)) +
    geom_point(data = oc, aes(x = year, y = estimate), shape = 21, size = 1.8, fill = ail_mode(mode)$paper,
               colour = col, stroke = 0.9) +
    geom_point(data = tm[tm$reference, ][1, ], aes(x = year, y = estimate), shape = 4, size = 1.6, colour = ink_mix(mode, 0.6)) +
    # v9.6 (main critique of v9.5): one later contrast, a separate fit (supplement Table S23, 2024 minus 2022,
    # major-group test of record); no ratio to the pooled estimate is implied
    annotate("segment", x = 2022, xend = 2024, y = -0.088, yend = -0.088, colour = ink_mix(mode, 0.7), linewidth = 0.4) +
    annotate("segment", x = c(2022, 2024), xend = c(2022, 2024), y = -0.088, yend = -0.082, colour = ink_mix(mode, 0.7), linewidth = 0.4) +
    annotate("text", x = 2021.8, y = -0.088, hjust = 1, size = 8, size.unit = "pt", family = ail_font(), colour = ink_mix(mode, 0.8),
             label = "2022 to 2024, fitted separately: −3.1% per sd\n(major-group 95%: −6.4% to −0.8%); added after the main result") +
    scale_x_continuous(breaks = 2015:2024, labels = function(x) sprintf("’%02d", x %% 100)) +
    scale_y_continuous(breaks = pc_breaks, labels = pc_lab) +
    coord_cartesian(ylim = c(-0.10, 0.045)) +
    labs(title = "Junior employment gradient by year, reference 2019 (×): a descriptive path",
         subtitle = "Every available ACS year; 95% intervals clustered by occupation (thick) and by major group (thin)",
         x = NULL, y = "percent per sd of exposure",
         caption = paste("ACS 1-year PUMS, 475 occupations, ages 22–25 vs 35–54, PPML with occupation × band, band × year and occupation × year effects.",
                         "CR1 intervals, not validated for the event study and not the tests of record. Post-freeze, exploratory. Dashed: ChatGPT (30 Nov 2022).", sep = "\n")) +
    theme_ailabor(mode)
}
ail_save(fig_t, "p4_timing_emp", out, height = 3.5)

# ---- accounting split: levels (left) and components under both bootstraps (right) ---------------
lv <- rd(file.path(pp, "analysis/decomposition_v5/decomposition_levels.csv"))
post <- aggregate(index ~ band + quintile, data = lv[lv$year %in% c(2023, 2024), ], FUN = mean)
post$x <- post$quintile + ifelse(grepl("^juniors", post$band), -0.12, 0.12)
sdrf <- file.path(out, "data/p4_levels_sdr.csv")
if (file.exists(sdrf)) {
  sd_ <- rd(sdrf)
  post <- merge(post, sd_[, c("band", "quintile", "lower_0.95", "upper_0.95")], by = c("band", "quintile"), all.x = TRUE)
} else { post$`lower_0.95` <- NA; post$`upper_0.95` <- NA }
dc <- rd(file.path(out, "data/p4_decomp_v92.csv"))
dc <- dc[dc$weights == "common" & dc$component != "majority contrast", ]
comps <- c("junior slope", "mid-career contribution", "relative slope")
dc$row <- (length(comps) + 1 - match(dc$component, comps))
oc2 <- dc[dc$bootstrap == "occupations", ]
mg2 <- dc[dc$bootstrap == "major groups", ]
fig_d <- function(mode) {
  m <- ail_mode(mode)
  j <- post[grepl("^juniors", post$band), ]
  s <- post[!grepl("^juniors", post$band), ]
  lab <- data.frame(x = 5.35, y = c(j$index[j$quintile == 5] - 1.5, s$index[s$quintile == 5] + 1.5),
                    label = c("juniors 22–25", "mid-career 35–54"),
                    colour = c(ail_col(blue, mode), ail_col(verm, mode)))
  a <- ggplot() +
    geom_hline(yintercept = 100, colour = ail_mix(m$ink, m$paper, 0.5), linewidth = 0.3) +
    geom_linerange(data = j[is.finite(j$`lower_0.95`), ], aes(x = x, ymin = `lower_0.95`, ymax = `upper_0.95`), colour = ail_col(blue, mode), linewidth = ail_lw(0.8)) +
    geom_linerange(data = s[is.finite(s$`lower_0.95`), ], aes(x = x, ymin = `lower_0.95`, ymax = `upper_0.95`), colour = ail_col(verm, mode), linewidth = ail_lw(0.8)) +
    geom_point(data = j, aes(x = x, y = index), colour = ail_col(blue, mode), shape = 16, size = 2.2) +
    geom_point(data = s, aes(x = x, y = index), colour = ail_col(verm, mode), shape = 17, size = 2.2) +
    ail_end_labels(lab, size_pt = 8) +
    scale_x_continuous(breaks = 1:5, labels = c("Q1\n(least)", "Q2", "Q3", "Q4", "Q5\n(most)"), limits = c(0.7, 6.4)) +
    labs(subtitle = "Employment in 2023–24, index 2015–19 = 100 (absolute;\n475 occupations; bars: 95% survey-sampling ranges only)",
         x = "exposure quintile", y = "index") +
    theme_ailabor(mode) + theme(plot.margin = margin(6, 40, 6, 6))
  col <- ail_col(green, mode)
  b <- ggplot() +
    geom_vline(xintercept = 0, colour = ail_mix(m$ink, m$paper, 0.5), linewidth = 0.3) +
    geom_linerange(data = mg2, aes(y = row, xmin = `lower_0.95`, xmax = `upper_0.95`),
                   colour = ail_mix(col, m$paper, 0.45), linewidth = ail_lw(0.7)) +
    geom_linerange(data = oc2, aes(y = row, xmin = `lower_0.95`, xmax = `upper_0.95`),
                   colour = ail_mix(col, m$paper, 0.8), linewidth = ail_lw(1.8)) +
    geom_point(data = oc2, aes(y = row, x = estimate), shape = 21, size = 1.8, fill = m$paper, colour = col, stroke = 0.9) +
    scale_y_continuous(breaks = seq_along(comps), labels = rev(comps), expand = expansion(add = 0.6)) +
    scale_x_continuous(breaks = pc_breaks, labels = pc_lab) +
    labs(subtitle = "Accounting split (455 occupations); 95% intervals\nresampling occupations (thick) or major groups (thin)",
         x = "percent per sd", y = NULL) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
  (a | b) + plot_layout(widths = c(1.1, 1)) +
    plot_annotation(
      title = "Young employment grew in the four higher-exposure quintiles;\nmid-career employment grew faster in three of those four",
      caption = paste(
        "ACS 2015–19 vs 2023–24, employed persons. Right: WLS slopes of each band's log growth on exposure,",
        "both bands' base-period weights; the mid-career contribution is minus its slope. The parts add exactly in log units;",
        "on this percent axis they combine multiplicatively, (1 + junior)/(1 + mid-career) - 1. Pairs bootstraps, 999 draws each.",
        "Post-freeze, descriptive; not the frozen PPML estimate.", sep = "\n"),
      theme = theme_ailabor(mode))
}
ail_save(fig_d, "p4_decomposition", out, height = 3.9)

# ---- joint draws of (b_J, b_S) ------------------------------------------------------------------
dr <- rd(file.path(pp, "analysis/exploratory_v92/k4_draws.csv"))
mgd <- dr[dr$set == "common_major", ]
ocd <- rd(file.path(pp, "analysis/exploratory_v6/e5_draws.csv"))
pt <- data.frame(bj = 0.009486442871458738, bs = 0.04527767441020418)
fig_j <- function(mode) {
  m <- ail_mode(mode)
  panel <- function(d, colour, sub) {
    ggplot() +
      geom_abline(slope = 1, intercept = 0, colour = ail_mix(m$ink, m$paper, 0.6), linewidth = 0.4) +
      geom_abline(slope = -1, intercept = 0, colour = ail_mix(m$ink, m$paper, 0.6), linewidth = 0.4, linetype = "22") +
      geom_hline(yintercept = 0, colour = ail_mix(m$ink, m$paper, 0.3), linewidth = 0.2) +
      geom_vline(xintercept = 0, colour = ail_mix(m$ink, m$paper, 0.3), linewidth = 0.2) +
      geom_point(data = d, aes(x = b_junior, y = b_midcareer), colour = ail_mix(ail_col(colour, mode), m$paper, 0.55),
                 size = 0.6, stroke = 0) +
      geom_point(data = pt, aes(x = bj, y = bs), shape = 21, size = 2.2, fill = m$paper, colour = m$ink, stroke = 0.9) +
      coord_equal(xlim = c(-0.12, 0.2), ylim = c(-0.06, 0.26)) +
      scale_x_continuous(labels = function(x) num(x)) + scale_y_continuous(labels = function(x) num(x)) +
      labs(subtitle = sub, x = expression("junior slope " * b[J]), y = expression("mid-career slope " * b[S])) +
      theme_ailabor(mode)
  }
  (panel(ocd, blue, "Resampling occupations") | panel(mgd, verm, "Resampling major groups")) +
    plot_annotation(
      title = "The relative slope is well determined; its split is not",
      caption = paste("999 bootstrap draws each, common weights. Solid line: b_J = b_S (relative slope zero; draws above it have b_J < b_S).",
                      "Dashed line: b_J = −b_S; above it the mid-career contribution is the larger part. Circle: point estimate.", sep = "\n"),
      theme = theme_ailabor(mode))
}
ail_save(fig_j, "p4_decomp_joint", out, height = 3.6)
