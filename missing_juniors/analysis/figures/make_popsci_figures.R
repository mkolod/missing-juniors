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
    geom_rect(data = ag, aes(xmin = -4.5, xmax = 4.5, ymin = row - 0.45, ymax = row + 0.45),
              fill = ail_mix(m$ink, m$paper, 0.09), colour = NA) +
    geom_vline(xintercept = 0, colour = ail_mix(m$ink, m$paper, 0.5), linewidth = 0.3) +
    ail_pointintervals(ag, blue, mode, x = "row", horizontal = TRUE, levels = LV2, point_size = 2.2) +
    scale_y_continuous(breaks = ag$row, labels = paste0("ages ", ag$band), expand = expansion(add = 0.6)) +
    scale_x_continuous(labels = pc, breaks = seq(-6, 4, 2)) + coord_cartesian(xlim = c(-7, 5)) +
    labs(title = "Ages 55–64 lost about as much ground as the juniors",
         subtitle = "Change in employment against ages 35–54, per step of AI exposure, 2015–19 to 2023–24",
         x = "relative change per step of exposure", y = NULL,
         caption = paste("Grey: about ±4.5%, the size the study set in advance as large enough to matter.",
                         NOTE, sep = "\n")) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
}
ail_save(fig_ages, "popsci_ages", out, height = 3.0)

# ---- 2. Juniors and seniors by exposure group ------------------------------------------------------
lv <- rd("popsci_levels.csv")
lv$x <- lv$quintile + ifelse(lv$series == "junior", -0.13, 0.13)
fig_levels <- function(mode) {
  j <- lv[lv$series == "junior", ]
  s <- lv[lv$series == "senior", ]
  lab <- data.frame(x = 5.35, y = c(j$estimate[j$quintile == 5] - 3, s$estimate[s$quintile == 5] + 3),
                    label = c("ages 22–25", "ages 35–54"),
                    colour = c(ail_col(blue, mode), ail_col(verm, mode)))
  ggplot() +
    ail_margin(0, mode) +
    ail_pointintervals(j, blue, mode, levels = LV2) +
    ail_pointintervals(s, verm, mode, levels = LV2) +
    ail_end_labels(lab, size_pt = 9) +
    scale_x_continuous(breaks = 2:5, labels = c("2nd", "3rd", "4th", "5th\n(most exposed)"),
                       limits = c(1.7, 6.1)) +
    scale_y_continuous(labels = pc) +
    labs(title = "Mid-career employment grew faster in exposed jobs; young workers' growth did not differ clearly",
         subtitle = "Employment growth, 2015–19 to 2023–24, relative to the least exposed fifth of jobs",
         x = "fifth of jobs by AI exposure", y = "growth relative to least exposed",
         caption = paste("Census American Community Survey, employment by occupation.", NOTE, sep = "\n")) +
    theme_ailabor(mode) + theme(plot.margin = margin(6, 40, 6, 6))
}
ail_save(fig_levels, "popsci_levels", out, height = 3.6)
