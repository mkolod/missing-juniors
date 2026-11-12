# Paper 4 v6: exploratory timing figure (docs/decisions.md 2026-11-12, specified before running).
# Draws analysis/exploratory_v6/e3_timing.csv (yearly PPML coefficients, CR1, reference 2019,
# including 2021-2022 for the ACS and 2020-2022 for the QWI). No estimation here.
# Usage (repo root): Rscript papers/p4_missing_juniors/analysis/figures/make_timing_figure.R
source("R/figures/theme_ailabor.R")
suppressPackageStartupMessages(library(patchwork))
d <- utils::read.csv("papers/p4_missing_juniors/analysis/exploratory_v6/e3_timing.csv", check.names = FALSE)
d$reference <- d$reference %in% c("True", "TRUE", TRUE)
out <- "papers/p4_missing_juniors/figures"
blue <- AIL_OKABE_ITO[["blue"]]
num <- function(x) sub("^-", "−", formatC(x, format = "f", digits = 3))
panel <- function(src, mode) {
  m <- ail_mode(mode)
  s <- d[d$source == src, ]
  ggplot() +
    annotate("rect", xmin = 2019.5, xmax = 2022.5, ymin = -Inf, ymax = Inf,
             fill = ail_mix(m$ink, m$paper, 0.06)) +
    geom_hline(yintercept = 0, colour = ail_mix(m$ink, m$paper, 0.5), linewidth = 0.3) +
    geom_vline(xintercept = 2022.92, colour = ail_mix(m$ink, m$paper, 0.6), linewidth = 0.3,
               linetype = "dashed") +
    ail_pointintervals(s[!s$reference, ], blue, mode, x = "year", levels = c(0.9, 0.95)) +
    geom_point(data = s[s$reference, ], aes(x = year, y = estimate), shape = 4, size = 1.6,
               colour = ail_mix(m$ink, m$paper, 0.6)) +
    scale_x_continuous(breaks = 2015:2025, labels = function(x) sprintf("’%02d", x %% 100)) +
    scale_y_continuous(labels = num) +
    labs(subtitle = src, x = NULL, y = "log points per sd of exposure") +
    theme_ailabor(mode)
}
fig <- function(mode) {
  (panel("Employment (ACS, juniors 22–25)", mode) | panel("Hiring (QWI, juniors 22–24)", mode)) +
    plot_annotation(
      title = "Exploratory timing: the junior–mid-career gradient by year, reference 2019 (×)",
      caption = paste(
        "Post-freeze, exploratory (decisions 2026-11-12). Each panel: the main PPML equation with exposure × junior × year terms, CR1",
        "intervals (90% thick, 95% thin), not the tests of record. Shaded: 2020–22, outside the main windows (no standard 2020 ACS file).",
        "Dashed: ChatGPT (30 Nov 2022).", sep = "\n"),
      theme = theme_ailabor(mode))
}
ail_save(fig, "p4_timing", out, height = 3.8)
