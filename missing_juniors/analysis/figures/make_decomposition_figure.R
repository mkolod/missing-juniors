# Paper 4 v5: post-freeze descriptive decomposition figure (docs/decisions.md 2026-11-12, specified
# before running). Draws the tidy CSVs written by analysis/decomposition_v5.py; no estimation here.
# Usage (repo root):
#   Rscript papers/p4_missing_juniors/analysis/figures/make_decomposition_figure.R [data_dir] [out_dir]
source("R/figures/theme_ailabor.R")
suppressPackageStartupMessages(library(patchwork))
args <- commandArgs(trailingOnly = TRUE)
data_dir <- if (length(args) >= 1) args[1] else "papers/p4_missing_juniors/analysis/decomposition_v5"
out <- if (length(args) >= 2) args[2] else "papers/p4_missing_juniors/figures"
blue <- AIL_OKABE_ITO[["blue"]]
verm <- AIL_OKABE_ITO[["vermillion"]]
green <- AIL_OKABE_ITO[["green"]]
num <- function(x, d = 2) sub("^-", "−", formatC(x, format = "f", digits = d))

lv <- utils::read.csv(file.path(data_dir, "decomposition_levels.csv"))
post <- aggregate(index ~ band + quintile, data = lv[lv$year %in% c(2023, 2024), ], FUN = mean)
post$x <- post$quintile + ifelse(grepl("^juniors", post$band), -0.12, 0.12)
cp <- utils::read.csv(file.path(data_dir, "decomposition_components.csv"), check.names = FALSE)
cp$row <- rev(seq_len(nrow(cp)))
cp$label <- c("junior component", "mid-career component", "relative gap (sum)")

fig <- function(mode) {
  m <- ail_mode(mode)
  j <- post[grepl("^juniors", post$band), ]
  s <- post[!grepl("^juniors", post$band), ]
  lab <- data.frame(x = 5.35, y = c(j$index[j$quintile == 5] - 1.5, s$index[s$quintile == 5] + 1.5),
                    label = c("juniors 22–25", "mid-career 35–54"),
                    colour = c(ail_col(blue, mode), ail_col(verm, mode)))
  a <- ggplot() +
    geom_hline(yintercept = 100, colour = ail_mix(m$ink, m$paper, 0.5), linewidth = 0.3) +
    geom_point(data = j, aes(x = x, y = index), colour = ail_col(blue, mode), size = 2.2) +
    geom_point(data = s, aes(x = x, y = index), colour = ail_col(verm, mode), size = 2.2) +
    ail_end_labels(lab, size_pt = 8) +
    scale_x_continuous(breaks = 1:5, labels = c("Q1\n(least)", "Q2", "Q3", "Q4", "Q5\n(most)"),
                       limits = c(0.7, 6.4)) +
    labs(subtitle = "Employment in 2023–24, index 2015–19 = 100\n(absolute; 475 occupations; no intervals)",
         x = "exposure quintile", y = "index") +
    theme_ailabor(mode) + theme(plot.margin = margin(6, 40, 6, 6))
  b <- ggplot() +
    geom_vline(xintercept = 0, colour = ail_mix(m$ink, m$paper, 0.5), linewidth = 0.3) +
    ail_pointintervals(cp, green, mode, x = "row", horizontal = TRUE, levels = c(0.9, 0.95)) +
    scale_y_continuous(breaks = cp$row, labels = cp$label, expand = expansion(add = 0.6)) +
    scale_x_continuous(labels = function(x) num(x)) +
    labs(subtitle = "Common-weight decomposition of the relative\ngradient (log points per sd; 455 occupations)",
         x = "log points per sd", y = NULL) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
  (a | b) + plot_layout(widths = c(1.1, 1)) +
    plot_annotation(
      title = "Post-freeze decomposition: junior and mid-career components of the relative gap",
      caption = paste(
        "ACS 2015–19 vs 2023–24, employed persons. Left: all 475 occupations; right: the 455 with positive counts. Components: WLS slopes of each band's",
        "log growth on exposure, common base-period weights; they sum exactly to the relative slope. 90/95% intervals from an",
        "occupation pairs bootstrap (999 draws). Descriptive, specified before running (decisions 2026-11-12); not the frozen PPML estimate.",
        sep = "\n"),
      theme = theme_ailabor(mode))
}
ail_save(fig, "p4_decomposition", out, height = 3.9)
