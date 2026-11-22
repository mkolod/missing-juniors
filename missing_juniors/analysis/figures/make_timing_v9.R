# Paper 4 v9: timing figures, the exploratory paths that include 2020-22 beside the frozen event
# studies (author's v9 brief, 2026-11-16). Presentation only; no estimation here.
# Draws analysis/exploratory_v6/e3_timing.csv (ACS yearly, CR1, post-freeze), figures/data/es_acs.csv
# (frozen H2 event study), analysis/exploratory_v9/c8_quarterly_es.csv (QWI quarterly incl. 2020-22,
# CR1, post-freeze check V9-C8) and figures/data/es_h1.csv (frozen H1 event study).
# Usage (repo root): Rscript papers/p4_missing_juniors/analysis/figures/make_timing_v9.R
source("R/figures/theme_ailabor.R")
suppressPackageStartupMessages(library(patchwork))
pp <- "papers/p4_missing_juniors"
out <- file.path(pp, "figures")
rd <- function(f) utils::read.csv(f, check.names = FALSE, encoding = "UTF-8")
blue <- AIL_OKABE_ITO[["blue"]]
num <- function(x, d = 2) sub("^-", "−", formatC(x, format = "f", digits = d))
# Log-scale axes are labelled in percent, 100(exp(x) - 1), at round percent values (author decision 2026-11-22);
# the plotted geometry is unchanged.
pc_breaks <- function(lim) log1p(pretty(100 * expm1(lim)) / 100)
pc_lab <- function(x) sub("^-", "−", format(round(100 * expm1(x), 1), trim = TRUE))
ink_mix <- function(mode, w) ail_mix(ail_mode(mode)$ink, ail_mode(mode)$paper, w)
isref <- function(x) x %in% c("True", "TRUE", TRUE)
CHATGPT <- as.Date("2022-11-30")
dec <- function(d) { d <- as.Date(d); as.numeric(format(d, "%Y")) + (as.numeric(format(d, "%j")) - 1) / 365 }

# ---- employment: exploratory yearly (2021-22 added) | frozen (2020-22 excluded) --------------------
ex <- rd(file.path(pp, "analysis/exploratory_v6/e3_timing.csv"))
ex <- ex[grepl("^Employment", ex$source), ]
ex$reference <- isref(ex$reference)
fr <- rd(file.path(out, "data/es_acs.csv"))
fr <- fr[fr$hyp == "H2", ]
fr$reference <- isref(fr$reference)
ylim_e <- c(-0.075, 0.035)
panel_y <- function(d, title, mode, shade_label) {
  ggplot() +
    annotate("rect", xmin = 2019.5, xmax = 2022.5, ymin = -Inf, ymax = Inf, fill = ink_mix(mode, 0.05)) +
    annotate("text", x = 2021, y = ylim_e[2] * 0.85, label = shade_label, size = 8, size.unit = "pt",
             family = ail_font(), colour = ink_mix(mode, 0.6)) +
    geom_hline(yintercept = 0, colour = ink_mix(mode, 0.5), linewidth = 0.3) +
    geom_vline(xintercept = dec(CHATGPT), colour = ink_mix(mode, 0.6), linewidth = 0.3, linetype = "22") +
    ail_pointintervals(d[!d$reference, ], blue, mode, x = "year", levels = c(0.9, 0.95)) +
    geom_point(data = d[d$reference, ], aes(x = year, y = estimate), shape = 4, size = 1.6, colour = ink_mix(mode, 0.6)) +
    scale_x_continuous(breaks = 2015:2024, labels = function(x) sprintf("’%02d", x %% 100)) +
    scale_y_continuous(labels = num) +
    coord_cartesian(ylim = ylim_e) +
    labs(subtitle = title, x = NULL, y = "log points per sd of exposure") +
    theme_ailabor(mode)
}
fig_emp <- function(mode) {
  (panel_y(ex, "Exploratory: all available years\n(2021 and 2022 added; no standard 2020 file)", mode, "2021–22\nadded") |
     panel_y(fr, "Frozen event study\n(2020–22 excluded by design)", mode, "2020–22\nexcluded")) +
    plot_annotation(
      title = "Junior employment gradient by year, reference 2019 (×): the two views side by side",
      caption = paste(
        "ACS 1-year PUMS, 475 OCC2010 occupations, ages 22–25 vs 35–54, PPML on weighted counts with occupation × band, band × year",
        "and occupation × year effects. Intervals 90% (thick) and 95% (thin), CR1 by occupation, not the tests of record.",
        "Left: post-freeze, exploratory (decisions 2026-11-12). Right: frozen. Dashed: ChatGPT (30 Nov 2022).", sep = "\n"),
      theme = theme_ailabor(mode))
}
# v9.2: the employment timing figure is now drawn by make_v92_figures.R (all years, occupation and
# major-group intervals); the frozen panel is in the supplement (p4_es_h2_h3). Kept for the record:
# ail_save(fig_emp, "p4_timing_emp", out, height = 3.9)

# ---- hiring: exploratory quarterly incl. 2020-22 (V9-C8) | frozen quarterly ---------------------------
hq <- rd(file.path(pp, "analysis/exploratory_v9/c8_quarterly_es.csv"))
hq$date <- as.Date(hq$date); hq$reference <- isref(hq$reference)
hf <- rd(file.path(out, "data/es_h1.csv"))
hf$date <- as.Date(hf$date); hf$reference <- isref(hf$reference)
ylim_h <- c(-0.15, 0.10)
panel_q <- function(d, title, mode, shade_label) {
  ggplot() +
    annotate("rect", xmin = as.Date("2020-01-01"), xmax = as.Date("2022-12-31"), ymin = -Inf, ymax = Inf,
             fill = ink_mix(mode, 0.05)) +
    annotate("text", x = as.Date("2021-07-01"), y = ylim_h[2] * 0.85, label = shade_label, size = 8,
             size.unit = "pt", family = ail_font(), colour = ink_mix(mode, 0.6)) +
    geom_hline(yintercept = 0, colour = ink_mix(mode, 0.5), linewidth = 0.3) +
    geom_vline(xintercept = CHATGPT, colour = ink_mix(mode, 0.6), linewidth = 0.3, linetype = "22") +
    ail_pointintervals(d[!d$reference, ], blue, mode, x = "date", levels = c(0.9, 0.95), point_size = 1.1) +
    geom_point(data = d[d$reference, ], aes(x = date, y = estimate), shape = 4, size = 1.3, colour = ink_mix(mode, 0.6)) +
    scale_x_date(date_breaks = "2 years", date_labels = "%Y") +
    scale_y_continuous(breaks = pc_breaks, labels = pc_lab) +
    coord_cartesian(ylim = ylim_h) +
    labs(subtitle = title, x = NULL, y = "percent per sd of exposure") +
    theme_ailabor(mode)
}
fig_hire <- function(mode) {
  (panel_q(hq, "Exploratory: every quarter, 2020–22 included\n(the planned quarterly display, computed after the freeze)", mode, "2020–22\nincluded") |
     panel_q(hf, "Frozen event study\n(2020–22 excluded by design)", mode, "2020–22\nexcluded")) +
    plot_annotation(
      title = "Junior hiring gradient by quarter, reference the four quarters of 2019 (×)",
      caption = paste(
        "QWI R2026Q3, 51 states × 258 bridged NAICS 4-digit units, new hires of 22–24 vs 35–54, PPML with the frozen effects.",
        "Intervals 90% (thick) and 95% (thin), CR1 by industry, not the tests of record. Left: post-freeze (check of 16 November 2026). Right: frozen.",
        "Dashed: ChatGPT (30 Nov 2022).", sep = "\n"),
      theme = theme_ailabor(mode))
}
ail_save(fig_hire, "p4_timing_hire", out, height = 3.9)
