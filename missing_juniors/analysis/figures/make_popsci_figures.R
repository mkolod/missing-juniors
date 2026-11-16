# Paper 4 plain-language figures (docs/figure_style.md). POST-FREEZE PRESENTATION, written
# 2026-11-10 for the manuscript draft: draws the tidy CSVs that ../../paper/make_tables.py wrote
# from analysis/findings.yaml (frozen run of 2026-11-09). No estimation here; percent = 100(e^b - 1).
# Usage (repo root):
#   Rscript papers/p4_missing_juniors/analysis/figures/make_popsci_figures.R [data_dir] [out_dir]
source("R/figures/theme_ailabor.R")

args <- commandArgs(trailingOnly = TRUE)
data_dir <- if (length(args) >= 1) args[1] else "papers/p4_missing_juniors/popsci/figures/data"
out <- if (length(args) >= 2) args[2] else "papers/p4_missing_juniors/popsci/figures"
blue <- AIL_OKABE_ITO[["blue"]]
verm <- AIL_OKABE_ITO[["vermillion"]]
rd <- function(f) utils::read.csv(file.path(data_dir, f), check.names = FALSE, encoding = "UTF-8")
pc <- function(x) sub("^-", "−", paste0(formatC(x, format = "f", digits = 0), "%"))
LV2 <- c(0.9, 0.95)
NOTE <- "Bars: 90% (thick) and 95% (thin) ranges. From the study's frozen results (9 Nov 2026)."

# ---- 1. Three age groups against 35-54-year-olds --------------------------------------------------
ag <- rd("popsci_ages.csv")
ag$row <- rev(seq_len(nrow(ag)))
fig_ages <- function(mode) {
  m <- ail_mode(mode)
  ggplot() +
    geom_vline(xintercept = 0, colour = ail_mix(m$ink, m$paper, 0.5), linewidth = 0.3) +
    ail_pointintervals(ag, blue, mode, x = "row", horizontal = TRUE, levels = c(0.95), point_size = 2.2) +
    scale_y_continuous(breaks = ag$row, labels = paste0("ages ", ag$band), expand = expansion(add = 0.6)) +
    scale_x_continuous(labels = pc, breaks = seq(-6, 4, 2)) + coord_cartesian(xlim = c(-7, 5)) +
    labs(title = "Young and older workers had estimated declines of similar size",
         subtitle = "Change in employment against ages 35–54, per step of AI exposure, 2015–19 to 2023–24",
         x = "relative change per step of exposure", y = NULL,
         caption = paste("Bars: 95% ranges. Each point compares that age group with ages 35–54. Similar estimates do not show equal effects,",
                         "and the 26–34 point estimate is near zero, not shown to be zero. Methods for each range: see the methods note.", sep = "\n")) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
}
ail_save(fig_ages, "popsci_ages", out, height = 3.0)

# ---- 2. Employment levels by exposure group (v6: absolute index, not relative to Q1) -----------
lv <- rd("popsci_levels_index.csv")
lv$x <- lv$quintile + ifelse(grepl("^juniors", lv$band), -0.13, 0.13)
fig_levels <- function(mode) {
  m <- ail_mode(mode)
  j <- lv[grepl("^juniors", lv$band), ]
  s <- lv[!grepl("^juniors", lv$band), ]
  lab <- data.frame(x = 5.35, y = c(j$index[j$quintile == 5] - 2, s$index[s$quintile == 5] + 2),
                    label = c("ages 22–25", "ages 35–54"),
                    colour = c(ail_col(blue, mode), ail_col(verm, mode)))
  ggplot() +
    geom_hline(yintercept = 100, colour = ail_mix(m$ink, m$paper, 0.5), linewidth = 0.3) +
    geom_segment(data = j, aes(x = x, xend = x, y = 100, yend = index), colour = ail_col(blue, mode), linewidth = 2.2) +
    geom_segment(data = s, aes(x = x, xend = x, y = 100, yend = index), colour = ail_col(verm, mode), linewidth = 2.2) +
    ail_end_labels(lab, size_pt = 9) +
    scale_x_continuous(breaks = 1:5, labels = c("1st\n(least exposed)", "2nd", "3rd", "4th", "5th\n(most exposed)"),
                       limits = c(0.6, 6.1)) +
    scale_y_continuous(labels = function(x) paste0(formatC(x, format = "f", digits = 0))) +
    labs(title = "Young employment grew in the four more-exposed groups; mid-career grew faster in the top three",
         subtitle = "Employment in 2023–24, where 100 = the same group's 2015–19 level",
         x = "fifth of jobs by AI exposure", y = "index (2015–19 = 100)",
         caption = paste("Estimated counts from a survey (American Community Survey), shown without uncertainty ranges, so small differences are",
                         "not precisely measured. Fifths: occupations ranked by exposure and split into five groups with about the same 2021",
                         "employment (not the same number of occupations). Different people are counted in each period, not the same people",
                         "followed over time; growth can still fall short of what would have happened otherwise.", sep = "\n")) +
    theme_ailabor(mode) + theme(plot.margin = margin(6, 40, 6, 6))
}
ail_save(fig_levels, "popsci_levels", out, height = 3.8)
