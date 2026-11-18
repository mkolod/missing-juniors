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

# ---- 1. Timeline (v9.2: replaces the age chart; the yearly path of the all-years fit, percent) -----
tl <- utils::read.csv("papers/p4_missing_juniors/figures/data/p4_timing_v92.csv", check.names = FALSE)
tl <- tl[tl$clusters == "occupations", ]
P <- function(b) 100 * (exp(b) - 1)
for (k in c("estimate", "lower_0.95", "upper_0.95")) tl[[k]] <- P(tl[[k]])
tl$reference <- tl$reference %in% c("True", "TRUE", TRUE)
fig_time <- function(mode) {
  m <- ail_mode(mode)
  d <- tl[!tl$reference, ]
  ggplot() +
    annotate("rect", xmin = 2019.5, xmax = 2020.5, ymin = -Inf, ymax = Inf, fill = ail_mix(m$ink, m$paper, 0.05)) +
    annotate("text", x = 2020, y = 3.2, label = "no 2020\ndata", size = 8, size.unit = "pt", family = ail_font(),
             colour = ail_mix(m$ink, m$paper, 0.6)) +
    geom_hline(yintercept = 0, colour = ail_mix(m$ink, m$paper, 0.5), linewidth = 0.3) +
    ail_pointintervals(d, blue, mode, x = "year", levels = c(0.95), point_size = 2.2) +
    geom_point(data = tl[tl$reference, ], aes(x = year, y = estimate), shape = 4, size = 2, colour = ail_mix(m$ink, m$paper, 0.6)) +
    annotate("text", x = 2019, y = 1.4, label = "2019 =\nstarting point", size = 8, size.unit = "pt", family = ail_font(),
             colour = ail_mix(m$ink, m$paper, 0.6)) +
    scale_x_continuous(breaks = 2015:2024, labels = function(x) sprintf("’%02d", x %% 100)) +
    scale_y_continuous(labels = pc) + coord_cartesian(ylim = c(-8, 4)) +
    labs(title = "The gap was already there in 2021–22 and widened in 2024",
         subtitle = "Young vs mid-career employment, per step of AI exposure, compared with 2019",
         x = NULL, y = "relative change per step",
         caption = paste("Bars: rough 95% ranges (a simpler method than the main test; they do not allow for related occupations moving together).",
                         "There is no standard survey file for 2020, so the chart cannot show when the gap opened. ChatGPT was released in late 2022.", sep = "\n")) +
    theme_ailabor(mode)
}
ail_save(fig_time, "popsci_timeline", out, height = 3.2)

# ---- 2. Employment levels by exposure group (v6: absolute index, not relative to Q1) -----------
lv <- rd("popsci_levels_index.csv")
lv$x <- lv$quintile + ifelse(grepl("^juniors", lv$band), -0.13, 0.13)
fig_levels <- function(mode) {
  m <- ail_mode(mode)
  lv$pct <- lv$index - 100
  j <- lv[grepl("^juniors", lv$band), ]
  s <- lv[!grepl("^juniors", lv$band), ]
  lab <- data.frame(x = 5.35, y = c(j$pct[j$quintile == 5] - 2, s$pct[s$quintile == 5] + 2),
                    label = c("ages 22–25", "ages 35–54"),
                    colour = c(ail_col(blue, mode), ail_col(verm, mode)))
  ggplot() +
    geom_hline(yintercept = 0, colour = ail_mix(m$ink, m$paper, 0.5), linewidth = 0.3) +
    { if (all(is.finite(lv$`lower_0.95`))) list(
        geom_linerange(data = j, aes(x = x, ymin = `lower_0.95` - 100, ymax = `upper_0.95` - 100), colour = ail_col(blue, mode), linewidth = ail_lw(0.9)),
        geom_linerange(data = s, aes(x = x, ymin = `lower_0.95` - 100, ymax = `upper_0.95` - 100), colour = ail_col(verm, mode), linewidth = ail_lw(0.9))) } +
    geom_point(data = j, aes(x = x, y = pct), colour = ail_col(blue, mode), shape = 16, size = 3) +
    geom_point(data = s, aes(x = x, y = pct), colour = ail_col(verm, mode), shape = 17, size = 3) +
    ail_end_labels(lab, size_pt = 9) +
    scale_x_continuous(breaks = 1:5, labels = c("1st\n(least exposed)", "2nd", "3rd", "4th", "5th\n(most exposed)"),
                       limits = c(0.6, 6.1)) +
    scale_y_continuous(labels = function(x) sub("^-", "−", paste0(ifelse(x > 0, "+", ""), formatC(x, format = "f", digits = 0), "%"))) +
    labs(title = "Young workers' estimated employment grew in the four more-exposed groups",
         subtitle = "Growth in estimated worker counts, 2015–19 to 2023–24, each age group against its own earlier level",
         x = "fifth of jobs by AI exposure", y = "estimated change",
         caption = paste("Survey estimates (American Community Survey). Bars: 95% survey-sampling ranges of the counts (80 replicate weights),",
                         "not the study's uncertainty about the gap. Different people are counted in each period. Fifths have about the same 2021 employment.", sep = "\n")) +
    theme_ailabor(mode) + theme(plot.margin = margin(6, 40, 6, 6))
}
ail_save(fig_levels, "popsci_levels", out, height = 3.8)
