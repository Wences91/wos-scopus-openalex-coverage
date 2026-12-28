# Web of Science, Scopus and OpenAlex: coverage comparison (2015–2024)

Code for the paper *Web of Science, Scopus, and OpenAlex: A Comparative Bibliometric Analysis of Coverage, Disciplinary Profiles, and Database Convergence* (Arroyo-Machado, Forchino & Torres-Salinas).

The dataset derived from this analysis is available in Zenodo: https://doi.org/10.5281/zenodo.25682790

## Scripts

| Script | What it does |
|---|---|
| `01_corpus.py` | Reads the three exports, keeps articles, reviews and letters, and counts records by document type, year and five-year period |
| `02_languages.py` | Language distribution, annual and five-year shares, and records with and without DOI by year |
| `03_areas.py` | Assigns the five disciplinary areas (1 SSH, 2 BHS, 3 PSE, 4 LES, 5 MCS), with annual and five-year shares and the records that remain unclassified |
| `04_overlap.py` | DOI-based overlap: pairwise, shared, exclusive, by area and by year, and description of the records indexed only in OpenAlex |
| `05_figures.R` | Figures 1–3 of the paper, from `fig_1.tsv`, `fig_2.tsv` and `fig_3.tsv` |

Run them in order with Python 3 (pandas, pyarrow) and R (ggplot2, dplyr, tidyr, scales, patchwork, ggforce). The scripts expect four files in the parent folder: the raw exports `wos.csv`, `scopus.csv` and `openalex.csv`, and `openalex_topics.csv`, with the main field of each OpenAlex record (`database_id`, `main_field_id`) in the open classification of research publications of van Eck (2025), available at https://doi.org/10.5281/zenodo.17442025

## Data

Web of Science and Scopus records cannot be shared under their licence terms, so the raw exports are not included. The aggregated counts and the records indexed only in OpenAlex are in the Zenodo dataset.
