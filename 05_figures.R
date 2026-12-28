library(ggplot2)
library(dplyr)
library(tidyr)
library(scales)
library(patchwork)
library(ggforce)

colours_db <- c("Web of Science" = "#7B4FA8", "Scopus" = "#F4A259", "OpenAlex" = "#5F8FC7")

theme_paper <- theme_classic(base_size = 9) +
  theme(axis.text = element_text(size = 8, color = "black"),
        axis.title = element_text(size = 9, face = "bold"),
        plot.title = element_text(size = 9.5, face = "bold"),
        legend.text = element_text(size = 8),
        legend.title = element_blank(),
        legend.key.size = unit(0.35, "cm"),
        legend.position = "bottom")

# Figure 1

areas <- c("Biomedical and Health Sciences", "Physical Sciences and Engineering",
           "Life and Earth Sciences", "Mathematics and Computer Science",
           "Social Sciences and Humanities")
colours_areas <- setNames(c("#2E4057", "#5B8C85", "#E3A6B4", "#F4A259", "#8B4513"), areas)
colours_text <- setNames(c("white", "white", "black", "black", "white"), areas)

df <- read.delim("fig_1.tsv") %>%
  group_by(Database) %>%
  mutate(Share = 100 * Publications / sum(Publications)) %>%
  ungroup() %>%
  mutate(Area = factor(Area, levels = areas),
         Database = factor(Database, levels = c("OpenAlex", "Scopus", "Web of Science")))

bars <- function(value, labels, title, xlab, axis) {
  ggplot(df, aes(x = Database, y = .data[[value]], fill = Area)) +
    geom_bar(stat = "identity", position = position_stack(reverse = TRUE), width = 0.65,
             color = "white", linewidth = 0.4) +
    geom_text(aes(label = labels(.data[[value]]), color = Area),
              position = position_stack(vjust = 0.5, reverse = TRUE), size = 2.6, show.legend = FALSE) +
    scale_fill_manual(values = colours_areas) +
    scale_color_manual(values = colours_text) +
    scale_y_continuous(labels = axis, expand = expansion(mult = c(0, 0.02))) +
    coord_flip() +
    labs(x = NULL, y = xlab, title = title) +
    guides(fill = guide_legend(nrow = 3, byrow = TRUE)) +
    theme_paper +
    theme(panel.grid.major.x = element_line(color = "grey90"))
}

fig_1 <- bars("Publications", label_number(scale = 1e-6, accuracy = 0.1), "a) Number of records",
              "Records (millions)", label_number(scale = 1e-6)) /
  bars("Share", label_percent(scale = 1, accuracy = 0.1), "b) Share of records",
       "% of classified records", label_percent(scale = 1)) +
  plot_layout(guides = "collect") & theme(legend.position = "bottom")
ggsave("fig_1.png", fig_1, width = 5.62, height = 3.675, dpi = 400, bg = "white")

# Figure 2

df <- read.delim("fig_2.tsv") %>%
  mutate(Database = factor(Database, levels = names(colours_db)))

lines <- function(value, title, ylab) {
  ggplot(df, aes(x = Year, y = .data[[value]], color = Database)) +
    geom_line(linewidth = 0.8) +
    geom_point(size = 1.6) +
    scale_color_manual(values = colours_db) +
    scale_x_continuous(breaks = 2015:2024) +
    scale_y_continuous(labels = label_percent(scale = 1), limits = c(0, 30), expand = c(0, 0)) +
    labs(x = NULL, y = ylab, title = title) +
    theme_paper +
    theme(axis.text.x = element_text(angle = 45, hjust = 1),
          panel.grid.major.y = element_line(color = "grey90"))
}

fig_2 <- lines("Non_English", "a) Languages other than English", "% of records") +
  lines("SSH", "b) Social Sciences and Humanities", "% of classified records") +
  plot_layout(guides = "collect") & theme(legend.position = "bottom")
ggsave("fig_2.png", fig_2, width = 6.695, height = 2.575, dpi = 400, bg = "white")

# Figure 3

n <- with(read.delim("fig_3.tsv"), setNames(DOIs, Set))
r <- sqrt(n[c("WoS", "Scopus", "OpenAlex")] / pi / 1e6)

lens <- function(d, a, b) {
  if (d >= a + b) return(0)
  if (d <= abs(a - b)) return(pi * min(a, b)^2)
  a^2 * acos((d^2 + a^2 - b^2) / (2 * d * a)) + b^2 * acos((d^2 + b^2 - a^2) / (2 * d * b)) -
    0.5 * sqrt((-d + a + b) * (d + a - b) * (d - a + b) * (d + a + b))
}
distance <- function(a, b, shared) uniroot(function(d) lens(d, a, b) - shared / 1e6, c(abs(a - b) + 1e-9, a + b))$root

d_ws <- distance(r["WoS"], r["Scopus"], n["WoS_Scopus"])
d_wo <- distance(r["WoS"], r["OpenAlex"], n["WoS_OpenAlex"])
d_so <- distance(r["Scopus"], r["OpenAlex"], n["Scopus_OpenAlex"])
x_w <- -d_wo
x_s <- -(d_so^2 + d_wo^2 - d_ws^2) / (2 * d_wo)
y_s <- -sqrt(max(d_so^2 - x_s^2, 0))
circles <- data.frame(Database = factor(c("OpenAlex", "Web of Science", "Scopus"), levels = names(colours_db)),
                      x = c(0, x_w, x_s), y = c(0, 0, y_s), r = r[c("OpenAlex", "WoS", "Scopus")])

pct <- function(a, b) sprintf("%.1f%%", 100 * n[a] / n[b])
num <- function(a) format(n[a], big.mark = ",")
left <- min(circles$x - circles$r)

fig_3 <- ggplot(circles) +
  geom_circle(aes(x0 = x, y0 = y, r = r, fill = Database), alpha = 0.45, color = "grey30", linewidth = 0.3) +
  scale_fill_manual(values = colours_db) +
  annotate("text", x = mean(c(x_w, x_s)), y = y_s / 2, size = 2.9, lineheight = 1.15,
           label = paste0("In all three\nWoS ", pct("All", "WoS"), "\nScopus ", pct("All", "Scopus"), "\nOpenAlex ", pct("All", "OpenAlex"))) +
  annotate("text", x = r["OpenAlex"] * 0.71, y = 0.2, size = 2.9, lineheight = 1.15,
           label = paste0("Only in\nOpenAlex\n", num("Only_OpenAlex"), "\n(", pct("Only_OpenAlex", "OpenAlex"), ")")) +
  annotate("text", x = left - 1.35, y = 2.1, size = 2.9, lineheight = 1.15,
           label = paste0("Only in WoS\n", num("Only_WoS"), "\n(", pct("Only_WoS", "WoS"), ")")) +
  annotate("text", x = left - 1.35, y = -2.9, size = 2.9, lineheight = 1.15,
           label = paste0("Only in Scopus\n", num("Only_Scopus"), "\n(", pct("Only_Scopus", "Scopus"), ")")) +
  annotate("segment", x = left - 0.55, y = 1.62, xend = -3.86, yend = 1.08, linewidth = 0.3, color = "grey30") +
  annotate("segment", x = left - 0.75, y = -2.08, xend = -3.9, yend = -1.6, linewidth = 0.3, color = "grey30") +
  coord_equal(xlim = c(left - 2.4, r["OpenAlex"] + 0.1), ylim = c(-r["OpenAlex"] - 0.1, r["OpenAlex"] + 0.1)) +
  theme_void(base_size = 9) +
  theme(legend.position = "bottom", legend.title = element_blank(), legend.text = element_text(size = 8),
        legend.key.size = unit(0.35, "cm"))
ggsave("fig_3.png", fig_3, width = 3.767, height = 3.557, dpi = 400, bg = "white")
