# Paper 4 figures, preregistration section 14 (docs/figure_style.md). POST-FREEZE PRESENTATION:
# written 2026-11-09 after the frozen real run; draws the tidy CSVs that make_inputs.py wrote from
# papers/p4_missing_juniors/analysis/findings.yaml (tag prereg-p4-v1 + logged deviation 1).
# No estimation here. Usage (repo root):
#   Rscript papers/p4_missing_juniors/analysis/figures/make_figures.R [data_dir] [out_dir]
# Margins Δ (preregistration section 2): H1, H2, S2 0.045; H3 0.03; S1 0.10 log points per sd of
# occupation exposure (Eloundou human β, OEWS-2021-weighted sd).
source("R/figures/theme_ailabor.R")
suppressPackageStartupMessages(library(patchwork))

args <- commandArgs(trailingOnly = TRUE)
data_dir <- if (length(args) >= 1) args[1] else "papers/p4_missing_juniors/figures/data"
out <- if (length(args) >= 2) args[2] else "papers/p4_missing_juniors/figures"
blue <- AIL_OKABE_ITO[["blue"]]
verm <- AIL_OKABE_ITO[["vermillion"]]
green <- AIL_OKABE_ITO[["green"]]
purple <- AIL_OKABE_ITO[["purple"]]
rd <- function(f) utils::read.csv(file.path(data_dir, f), check.names = FALSE, encoding = "UTF-8")
num <- function(x, d = 3) sub("^-", "−", formatC(x, format = "f", digits = d))
# Log-scale axes are labelled in percent, 100(exp(x) - 1), at round percent values (author decision 2026-11-22);
# the plotted geometry is unchanged.
pc_breaks <- function(lim) log1p(pretty(100 * expm1(lim)) / 100)
pc_lab <- function(x) sub("^-", "−", format(round(100 * expm1(x), 1), trim = TRUE))
pv <- function(p) ifelse(is.na(p), "–", ifelse(p < 0.001, "<0.001", formatC(p, format = "f", digits = 3)))
peq <- function(p) ifelse(p < 0.001, "p < 0.001", paste("p =", pv(p)))
ci <- function(lo, hi, d = 3) sprintf("[%s, %s]", num(lo, d), num(hi, d))
cap <- function(...) paste(c(...), collapse = "\n")
ink_mix <- function(mode, w) ail_mix(ail_mode(mode)$ink, ail_mode(mode)$paper, w)
POST <- "Post-freeze presentation of the frozen run (2026-11-09); numbers from findings.yaml."
DELTA_NOTE <- "Gray: ±Δ, preregistered (prereg. §2)."
dec_year <- function(d) {
  d <- as.Date(d)
  y <- as.numeric(format(d, "%Y"))
  y + (as.numeric(format(d, "%j")) - 1) / 365
}
CHATGPT <- as.Date("2022-11-30")
LV3 <- c(0.5, 0.9, 0.95)
LV2 <- c(0.9, 0.95)

# ---- 1. H1 event study, quarterly -------------------------------------------------------------
es1 <- rd("es_h1.csv")
es1$date <- as.Date(es1$date)
es1$reference <- es1$reference %in% c("True", "TRUE", TRUE)
meta <- rd("es_meta.csv")
m1 <- meta[meta$hyp == "H1", ]
fig_es_h1 <- function(mode) {
  e <- es1[!es1$reference, ]
  r <- es1[es1$reference, ]
  ggplot() +
    ail_recessions(mode, from = "2014-01-01", to = "2026-06-30") +
    annotate("rect", xmin = as.Date("2020-01-01"), xmax = as.Date("2022-12-31"), ymin = -Inf,
             ymax = Inf, fill = ink_mix(mode, 0.05)) +
    annotate("text", x = as.Date("2021-07-01"), y = 0.085, label = "2020–22\nexcluded",
             size = 8, size.unit = "pt", family = ail_font(), colour = ink_mix(mode, 0.6)) +
    ail_margin(0.045, mode) +
    geom_vline(data = data.frame(x = CHATGPT), aes(xintercept = x), colour = ink_mix(mode, 0.6), linewidth = 0.3,
               linetype = "22") +
    annotate("text", x = CHATGPT, y = -0.135, label = "ChatGPT, 30 Nov 2022", hjust = -0.05,
             size = 8, size.unit = "pt", family = ail_font(), colour = ink_mix(mode, 0.6)) +
    ail_pointintervals(e, blue, mode, x = "date", levels = LV2, point_size = 1.3) +
    geom_point(data = r, aes(x = date, y = estimate), shape = 4, size = 1.4,
               colour = ink_mix(mode, 0.6)) +
    scale_x_date(date_breaks = "1 year", date_labels = "%Y") +
    scale_y_continuous(labels = function(x) num(x, 2)) +
    coord_cartesian(ylim = c(-0.14, 0.09)) +
    labs(title = "Junior hiring (secondary): junior–mid-career new-hires gap by exposure",
         subtitle = sprintf(paste0("Quarterly coefficients, reference 2019 (×). Pre-trend test (bootstrap, of record) %s;\n",
                                   "asymptotic Wald %s; Rambachan–Roth M̄ = 1 interval %s;\n",
                                   "reported as association; frozen gate in supplement"),
                            peq(m1$pretest_p_boot), peq(m1$wald_pre_p_asymptotic),
                            ci(m1$rm1_lb, m1$rm1_ub)),
         x = NULL, y = "log points per sd of exposure") +
    theme_ailabor(mode) +
    labs(caption = cap(
      "QWI R2026Q3, 51 states × 258 bridged NAICS 4-digit units, ages 22–24 vs 35–54, HirN, PPML.",
      "Intervals 90% (thick) and 95% (thin), CR1 by industry, normal. The 2020 NBER recession lies inside the excluded years.",
      paste(DELTA_NOTE, "Δ = 0.045 applies to the pooled estimate; shown for scale."), POST))
}
ail_save(fig_es_h1, "p4_es_h1", out, height = 4.2)

# ---- 2. H2 and H3 event studies, yearly ---------------------------------------------------------
esa <- rd("es_acs.csv")
esa$reference <- esa$reference %in% c("True", "TRUE", TRUE)
rec <- AIL_NBER_RECESSIONS
rec <- rec[rec$trough >= as.Date("2014-01-01"), ]
panel_es_acs <- function(h, delta, title, mode, ylim) {
  e <- esa[esa$hyp == h & !esa$reference, ]
  r <- esa[esa$hyp == h & esa$reference, ]
  m <- meta[meta$hyp == h, ]
  ggplot() +
    annotate("rect", xmin = dec_year(rec$peak), xmax = dec_year(rec$trough), ymin = -Inf,
             ymax = Inf, fill = ink_mix(mode, 0.10)) +
    annotate("rect", xmin = 2019.5, xmax = 2022.5, ymin = -Inf, ymax = Inf,
             fill = ink_mix(mode, 0.05)) +
    ail_margin(delta, mode) +
    annotate("text", x = 2021, y = ylim[1] * 0.92, label = "2020–22\nexcluded", size = 8,
             size.unit = "pt", family = ail_font(), colour = ink_mix(mode, 0.6)) +
    geom_vline(xintercept = dec_year(CHATGPT), colour = ink_mix(mode, 0.6), linewidth = 0.3,
               linetype = "22") +
    ail_pointintervals(e, blue, mode, x = "year", levels = LV2) +
    geom_point(data = r, aes(x = year, y = estimate), shape = 4, size = 1.6,
               colour = ink_mix(mode, 0.6)) +
    scale_x_continuous(breaks = 2015:2024) +
    scale_y_continuous(labels = function(x) num(x, 2)) +
    coord_cartesian(ylim = ylim) +
    labs(subtitle = sprintf("%s\npre-trend test (bootstrap) %s\nRM M̄ = 1 %s\nreported as association; frozen gate in supplement", title,
                            peq(m$pretest_p_boot), ci(m$rm1_lb, m$rm1_ub)),
         x = NULL, y = "log points per sd") +
    theme_ailabor(mode)
}
fig_es_acs <- function(mode) {
  (panel_es_acs("H2", 0.045, "H2 junior employment (Δ = 0.045)", mode, c(-0.08, 0.06)) |
     panel_es_acs("H3", 0.03, "H3 junior–mid-career pay gap (Δ = 0.03)", mode, c(-0.042, 0.035))) +
    plot_annotation(
      title = "Junior employment and pay gap (confirmatory): event studies, reference 2019 (×)",
      caption = cap(
        "ACS 1-year PUMS 2015–19 vs 2023–24, 475 OCC2010 occupations; ages 22–25 vs 35–54. H2: PPML on weighted counts,",
        "CR1 by occupation, normal; H3: WLS on log FTFY earnings, CR3 by occupation, t(473). Intervals 90% (thick), 95% (thin).",
        "Dashed: ChatGPT (30 Nov 2022); shaded: NBER recessions (2020, inside the excluded years).",
        paste(DELTA_NOTE, "Δ applies to the pooled estimate; shown for scale."), POST),
      theme = theme_ailabor(mode))
}
ail_save(fig_es_acs, "p4_es_h2_h3", out, height = 4.2)

# ---- 3. Levels by exposure quintile (S6) --------------------------------------------------------
lv <- rd("levels_quintiles.csv")
lv$reference <- lv$reference %in% c("True", "TRUE", TRUE)
series <- c("junior", "senior", "junior − senior (triple difference)")  # data labels; shown as mid-career
off <- c(-0.2, 0, 0.2)
cols <- c(blue, verm, green)
lv$x <- lv$quintile + off[match(lv$series, series)]
panel_lv <- function(src, mode) {
  d <- lv[lv$source == src, ]
  p <- ggplot() + ail_margin(0, mode)
  for (i in seq_along(series)) {
    e <- d[d$series == series[i] & !d$reference, ]
    p <- p + ail_pointintervals(e, cols[i], mode, x = "x", levels = LV2, point_size = 1.4)
  }
  lab <- d[d$quintile == 5 & !d$reference, ]
  lab$colour <- vapply(lab$series, function(s) ail_col(cols[match(s, series)], mode), "")
  lab <- lab[order(lab$estimate), ]
  gap <- 0.06 * diff(range(c(d[["lower_0.95"]], d[["upper_0.95"]]), na.rm = TRUE))
  yy <- lab$estimate
  for (i in seq_along(yy)[-1]) yy[i] <- max(yy[i], yy[i - 1] + gap)
  lab$y <- yy
  lab$x <- 5.45
  lab$label <- c(junior = "juniors", senior = "mid-career",
                 "junior − senior (triple difference)" = "difference")[lab$series]
  p + geom_point(data = d[d$reference, ], aes(x = x, y = estimate), shape = 4, size = 1.4,
                 colour = ink_mix(mode, 0.6)) +
    ail_end_labels(lab, size_pt = 8) +
    scale_x_continuous(breaks = 1:5, labels = c("Q1\n(reference)", "Q2", "Q3", "Q4", "Q5\n(most exposed)"),
                       limits = c(0.7, 6.2)) +
    scale_y_continuous(breaks = pc_breaks, labels = pc_lab) +
    labs(subtitle = src, x = "employment-weighted exposure quintile", y = "post − pre, percent") +
    theme_ailabor(mode) + theme(plot.margin = margin(6, 62, 6, 6))
}
fig_levels <- function(mode) {
  (panel_lv("QWI new hires (H1 cells)", mode) | panel_lv("ACS employment (H2 cells)", mode)) +
    plot_annotation(
      title = "Junior and mid-career growth by AI exposure, relative to the least exposed fifth (Q1)",
      caption = cap(
        "Juniors 22–24 (QWI) or 22–25 (ACS), mid-career 35–54. Each band: PPML of its level on quintile × Post (Q1 the",
        "reference), unit and time effects. Difference: junior − mid-career, the binned triple difference. All series are relative to Q1,",
        "not absolute change; the separate fits weight cells differently and need not add up. Intervals 90/95%, CR1, normal.", POST),
      theme = theme_ailabor(mode))
}
ail_save(fig_levels, "p4_levels_quintiles", out, height = 4.2)

# ---- 4. All estimates against their margins ---------------------------------------------------
es <- rd("estimates.csv")
es$text <- sprintf("%s\nβ %s, 90%% %s, p %s%s · %s", es$name, num(es$estimate),
                   ci(es[["lower_0.9"]], es[["upper_0.9"]]), pv(es$p),
                   ifelse(is.na(es$p_adj), "", sprintf(", %s %s", es$adj, pv(es$p_adj))), es$label)
panel_est <- function(d, title, mode, xlim, xlab = "log points per sd of exposure") {
  d$row <- rev(seq_len(nrow(d)))
  f <- ink_mix(mode, 0.09)
  p <- ggplot() +
    geom_rect(data = d, aes(xmin = -delta, xmax = delta, ymin = row - 0.45, ymax = row + 0.45),
              fill = f, colour = NA) +
    geom_vline(xintercept = 0, colour = ink_mix(mode, 0.5), linewidth = 0.3)
  a <- d[!is.na(d[["lower_0.5"]]), ]
  b <- d[is.na(d[["lower_0.5"]]), ]
  if (nrow(a)) p <- p + ail_pointintervals(a, blue, mode, x = "row", horizontal = TRUE, levels = LV3)
  if (nrow(b)) p <- p + ail_pointintervals(b, blue, mode, x = "row", horizontal = TRUE, levels = LV2)
  p + scale_y_continuous(breaks = d$row, labels = d$text, expand = expansion(add = 0.6)) +
    scale_x_continuous(labels = function(x) num(x, 2)) +
    coord_cartesian(xlim = xlim) +
    labs(subtitle = title, x = xlab, y = NULL) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
}
fig_estimates <- function(mode) {
  a <- panel_est(es[es$panel == "Confirmatory (Holm over H2, H3)", ],
                 "Confirmatory family (Holm over H2, H3); gray: ±Δ of each row (0.045, 0.03)", mode,
                 c(-0.08, 0.08))
  b <- panel_est(es[es$hyp %in% c("H1", "S2"), ],
                 "Secondary family (BH at 10% over H1, S1 ACS employment, S2); Δ = 0.045", mode,
                 c(-0.12, 0.12))
  s <- es[es$hyp == "S1", ]
  c1 <- panel_est(s, "S1 software group (Δ = 0.10): ACS employment in the secondary family; QWI and pay outside it",
                  mode, c(-0.45, 0.45), "log points, software group against size-matched placebo groups")
  (a / b / c1) + plot_layout(heights = c(2, 2, 3)) +
    plot_annotation(
      title = "Paper 4: preregistered estimates against their margins",
      caption = cap(
        "Labels follow the preregistered rule (prereg. §2): detected = adjusted p < 0.05 (BH q < 0.10); no difference of practical size =",
        "90% interval inside ±Δ; else inconclusive. The frozen code gives detected precedence (H3 meets both conditions).",
        "H1, H2: wild score bootstrap test of record, inverted 90/95% intervals (no 50%). H3: CR3, t(473), 50/90/95%. S1: matched",
        "randomization test, inverted 90/95%. S2: wild score bootstrap p, CR1 interval. No-power statement (prereg. §2): simulated",
        "MDEs above the margins (S2 1.48 × Δ; S1 about 1–2.3 × Δ), so inconclusive was the expected outcome even at an effect of Δ.", POST),
      theme = theme_ailabor(mode))
}
ail_save(fig_estimates, "p4_estimates", out, height = 7.2)

# ---- 5. Robustness ladders --------------------------------------------------------------------
rb <- rd("robustness.csv")
gcol <- c(main = blue, check = blue, measure = green, placebo = verm, descriptive = purple)
gname <- c(main = "main", check = "robustness (§9)", measure = "exposure measures (§5)",
           placebo = "placebos (§8)", descriptive = "rate control (descriptive, §6.5)")
fig_rb <- function(h, delta, title, extra = NULL) {
  d <- rb[rb$hyp == h, ]
  d$text <- sprintf("%s  %s %s", d$name, num(d$estimate), ci(d[["lower_0.9"]], d[["upper_0.9"]]))
  d$grp <- factor(gname[d$group], levels = gname)
  d$y <- factor(d$text, levels = rev(d$text))
  function(mode) {
    p <- ggplot() + ail_margin(delta, mode, axis = "x")
    for (g in names(gcol)) {
      e <- d[d$group == g, ]
      if (!nrow(e)) next
      a <- e[!is.na(e[["lower_0.5"]]), ]
      b <- e[is.na(e[["lower_0.5"]]), ]
      if (nrow(a)) p <- p + ail_pointintervals(a, gcol[[g]], mode, x = "y", horizontal = TRUE, levels = LV3, point_size = 1.4)
      if (nrow(b)) p <- p + ail_pointintervals(b, gcol[[g]], mode, x = "y", horizontal = TRUE, levels = LV2, point_size = 1.4)
    }
    p + facet_grid(grp ~ ., scales = "free_y", space = "free_y") +
      scale_x_continuous(labels = function(x) num(x, 2)) +
      labs(title = title, x = "log points per sd of exposure", y = NULL,
           caption = cap(
             sprintf("Gray: ±Δ = %s, preregistered (prereg. §2). Estimate and 90%% interval in the label.", num(delta, 3)),
             "Intervals 50/90/95% (thick to thin) from the stored CR1 (H1, H2) or CR3 (H3) SEs, as stored; main of record and",
             "the descriptive rate-control rows (pairs bootstrap, failing the dry-run check) as stored. Robustness rows keep CR1",
             "(prereg. §7). Placebo treatments (Webb robots, RTI) sit with the measures in the BH family of section 7.", extra, POST)) +
      theme_ailabor(mode) +
      theme(panel.grid.major.y = element_blank(), strip.text.y = element_text(angle = 0, hjust = 0))
  }
}
n_rows <- function(h) sum(rb$hyp == h)
ail_save(fig_rb("H1", 0.045, "H1 (secondary, replication): robustness, placebos and exposure measures",
                "Row 16 shows the lowest and highest of the 19 leave-one-sector-out estimates (all 19 in RESULTS.md)."),
         "p4_robustness_h1", out, height = 1.6 + 0.2 * n_rows("H1"))
ail_save(fig_rb("H2", 0.045, "H2 (confirmatory): robustness, placebos and exposure measures"),
         "p4_robustness_h2", out, height = 1.6 + 0.2 * n_rows("H2"))
ail_save(fig_rb("H3", 0.03, "H3 (confirmatory): robustness, placebos and exposure measures"),
         "p4_robustness_h3", out, height = 1.6 + 0.2 * n_rows("H3"))

# ---- 6. Software group against its placebo groups (S1) ----------------------------------------
s1 <- rd("s1_placebo.csv")
s1$row <- rev(seq_len(nrow(s1)))
s1$text <- sprintf("%s\nsoftware %s, randomization p %s, 95%% %s", s1$test, num(s1$statistic),
                   pv(s1$p), ci(s1$lo95, s1$hi95))
fig_s1 <- function(mode) {
  g <- ink_mix(mode, 0.45)
  ggplot() +
    ail_margin(0.10, mode, axis = "x") +
    geom_linerange(data = s1, aes(y = row, xmin = placebo_q025, xmax = placebo_q975), colour = g,
                   linewidth = ail_lw(0.7)) +
    geom_linerange(data = s1, aes(y = row, xmin = placebo_q05, xmax = placebo_q95), colour = g,
                   linewidth = ail_lw(1.6)) +
    geom_point(data = s1, aes(y = row, x = placebo_q50), shape = 124, size = 3, colour = g) +
    geom_point(data = s1, aes(y = row + 0.22, x = statistic), shape = 21, size = 2.2,
               fill = ail_col(blue, mode), colour = ail_col(blue, mode)) +
    annotate("text", x = s1$statistic, y = s1$row + 0.42, label = "software group", size = 8,
             size.unit = "pt", family = ail_font(), colour = ail_col(blue, mode)) +
    scale_y_continuous(breaks = s1$row, labels = s1$text, expand = expansion(add = 0.6)) +
    scale_x_continuous(labels = function(x) num(x, 2)) +
    labs(title = "S1: the software group's statistic against 999 size-matched placebo groups",
         x = "one-step statistic, log points (software indicator × Post × junior)", y = NULL,
         caption = cap(
           "Gray: placebo groups' 5–95% (thick) and 2.5–97.5% (thin) quantiles and median, as stored; the 999 draws are not in the",
           "record, so a quantile dotplot (prereg. §14 item 6) cannot be drawn from it. Pools: 20 nearest units in 2019 junior size per",
           "member (ACS: OCC2010 1010, 1020; QWI: NAICS 5415, 5132). Shaded: ±Δ = 0.10. QWI is descriptive (P4-b).", POST)) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
}
ail_save(fig_s1, "p4_s1_placebo", out, height = 3.6)

# ---- 7. Who loses (S5) ------------------------------------------------------------------------
s5 <- rd("s5_groups.csv")
dims <- c("Education", "Sex", "Race and origin", "Nativity")
panel_s5 <- function(h, delta, title, mode) {
  d <- s5[s5$hyp == h, ]
  d$text <- sprintf("%s  %s, q %s", d$group, num(d$estimate), pv(d$q_bh))
  d$dim <- factor(d$dimension, levels = dims)
  d$y <- factor(d$text, levels = rev(d$text))
  ggplot() + ail_margin(delta, mode, axis = "x") +
    ail_pointintervals(d, blue, mode, x = "y", horizontal = TRUE, levels = LV3, point_size = 1.4) +
    facet_grid(dim ~ ., scales = "free_y", space = "free_y") +
    scale_x_continuous(labels = function(x) num(x, 2)) +
    labs(subtitle = title, x = "log points per sd of exposure", y = NULL) +
    theme_ailabor(mode) +
    theme(panel.grid.major.y = element_blank(), strip.text.y = element_text(angle = 0, hjust = 0))
}
fig_s5 <- function(mode) {
  (panel_s5("H2", 0.045, "H2 junior employment by group (Δ = 0.045)", mode) /
     panel_s5("H3", 0.03, "H3 junior–mid-career pay gap by group (Δ = 0.03)", mode)) +
    plot_annotation(
      title = "S5, who loses: H2 and H3 within groups",
      caption = cap(
        "Estimate and BH q (S5 family, 24 tests, prereg. §7) in the label. Intervals 50/90/95%: H2 CR1 normal, H3 CR3 t(G − 1).",
        "Section 11 asks for missing jobs and pay by group; the frozen record stores the coefficients only, so this figure shows them.",
        POST),
      theme = theme_ailabor(mode))
}
ail_save(fig_s5, "p4_s5_groups", out, height = 8.0)

# ---- 8. M1 pipeline projection ----------------------------------------------------------------
m1d <- rd("m1_projection.csv")
ord <- m1d[m1d$year == 2032, ]
ord <- ord$group[order(ord$central, decreasing = TRUE)]
m1d$y <- factor(m1d$group, levels = ord)
for (k in c("central", "lower_0.9", "upper_0.9", "lower_0.95", "upper_0.95")) m1d[[k]] <- m1d[[k]] / 1000
m1d$estimate <- m1d$central
fig_m1 <- function(mode) {
  panel <- function(y) {
    d <- m1d[m1d$year == y, ]
    ggplot() +
      geom_vline(xintercept = 0, colour = ink_mix(mode, 0.5), linewidth = 0.3) +
      ail_pointintervals(d, verm, mode, x = "y", horizontal = TRUE, levels = LV2, point_size = 1.3) +
      scale_x_continuous(labels = function(x) num(x, 0)) +
      labs(subtitle = sprintf("%d (juniors of %d, 9 years on); total %sk", y, y - 9,
                              num(sum(d$central), 0)), x = "thousands of workers aged 31–34", y = NULL) +
      theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
  }
  (panel(2032) | (panel(2033) + theme(axis.text.y = element_blank()))) +
    plot_annotation(
      title = "Illustrative scenario: next-stage workers if the relative junior gap persisted (accounting, no label)",
      caption = cap(
        "ΔS = π · ΔJ, π = N(31–34, 2019) / N(22–25, 2010) by occupation, ΔJ from β₂ of record for occupations above mean exposure.",
        "Bands: β₂'s 90% and 95% intervals crossed with π's replicate-weight (SDR) uncertainty; no 50% band. Groups at 0 have no",
        "occupation above mean exposure. Ignores re-entry, mid-career entry from other occupations and any change in π.",
        "2034 needs ACS 2025 (not released). The total is the sum of the group centres; no band for it is stored.", POST),
      theme = theme_ailabor(mode))
}
ail_save(fig_m1, "p4_m1_projection", out, height = 5.0)
cat("done\n")
