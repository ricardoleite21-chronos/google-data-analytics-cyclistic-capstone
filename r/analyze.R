# Run from the repository root: Rscript r/analyze.R outputs/demo
# The Python staging pipeline owns row-level validation; this R stage implements
# analytical queries in DuckDB, tidyverse analysis, and ggplot2 visualization.
args <- commandArgs(trailingOnly = TRUE)
input <- if (length(args)) args[[1]] else "outputs/demo"
stopifnot(file.exists(file.path(input, "clean_rides.csv")),
          file.exists(file.path(input, "quality.json")))
suppressPackageStartupMessages({
  library(DBI)
  library(duckdb)
  library(dplyr)
  library(ggplot2)
  library(readr)
  library(jsonlite)
})
main <- function() {
  quality <- jsonlite::fromJSON(file.path(input, "quality.json"))
  label <- if (isTRUE(quality$synthetic)) "DADOS SINTÉTICOS — DEMONSTRAÇÃO" else "DIVVY — 2023"
  out <- file.path(input, "r")
  dir.create(out, recursive = TRUE, showWarnings = FALSE)
  con <- dbConnect(duckdb::duckdb(), dbdir = file.path(out, "rides.duckdb"))
  on.exit(dbDisconnect(con, shutdown = TRUE))
  file <- as.character(dbQuoteString(con, normalizePath(file.path(input, "clean_rides.csv"),
                                                       winslash = "/", mustWork = TRUE)))
  dbExecute(con, paste0("CREATE OR REPLACE TABLE raw_rides AS SELECT * FROM read_csv_auto(", file, ", header=true, all_varchar=true)"))
  dbExecute(con, "CREATE OR REPLACE TABLE rides AS SELECT ride_id, rider_type, bike_type, started_at, CAST(duration_seconds AS DOUBLE) AS duration_seconds, month, CAST(weekday AS INTEGER) AS weekday, CAST(hour AS INTEGER) AS hour, CAST(weekend AS INTEGER) AS weekend, CAST(missing_station AS INTEGER) AS missing_station FROM raw_rides")
  checks <- list()
  for (query in sort(list.files("sql", pattern = "\\.sql$", full.names = TRUE))) {
    result <- dbGetQuery(con, paste(readLines(query, warn = FALSE), collapse = "\n"))
    name <- paste0(tools::file_path_sans_ext(basename(query)), ".csv")
    reference <- read_csv(file.path(input, name), show_col_types = FALSE)
    stopifnot(identical(names(result), names(reference)), nrow(result) == nrow(reference))
    for (column in names(result)) {
      if (is.numeric(reference[[column]])) {
        stopifnot(all(abs(as.numeric(result[[column]]) -
                          as.numeric(reference[[column]])) <= 1e-7))
      } else {
        stopifnot(identical(as.character(result[[column]]), as.character(reference[[column]])))
      }
    }
    write_csv(result, file.path(out, name))
    checks[[length(checks) + 1]] <- list(query = basename(query), rows = nrow(result), status = "PASS")
  }
  summary <- read_csv(file.path(out, "01_rider_summary.csv"), show_col_types = FALSE)
  stopifnot(sum(summary$trips) == quality$counts$accepted)
  monthly <- read_csv(file.path(out, "02_monthly.csv"), show_col_types = FALSE) |>
    mutate(month = as.Date(paste0(month, "-01")))
  quality_check <- dbGetQuery(con, "SELECT COUNT(*) AS n, COUNT(DISTINCT ride_id) AS unique_ids FROM rides")
  stopifnot(quality_check$n == quality_check$unique_ids)
  p <- ggplot(monthly, aes(month, trips, color = rider_type)) +
    geom_line(linewidth = 1.2) + geom_point(size = 2) +
    scale_color_manual(values = c(casual = "#C4672C", member = "#147C82"),
                       labels = c(casual = "Casual", member = "Assinante")) +
    scale_x_date(date_breaks = "1 month", date_labels = "%m") +
    scale_y_continuous(limits = c(0, NA), labels = function(x) format(x, big.mark = ".", decimal.mark = ",", scientific = FALSE, trim = TRUE)) +
    labs(title = "Viagens por mês e categoria", subtitle = label,
         x = NULL, y = "Viagens", color = "Categoria") +
    theme_minimal(base_size = 13) +
    theme(legend.position = "bottom", panel.grid.minor = element_blank())
  ggsave(file.path(out, "monthly_r.png"), p, width = 10, height = 5, dpi = 150)
  report <- list(engine = "R/DuckDB", r_version = R.version.string,
                 duckdb_version = as.character(packageVersion("duckdb")),
                 mode = quality$mode, rows = as.numeric(quality_check$n),
                 unique_ids = as.numeric(quality_check$unique_ids), checks = checks)
  jsonlite::write_json(report, file.path(out, "validation.json"), pretty = TRUE, auto_unbox = TRUE)
  writeLines(c("PASS: six SQL marts match SQLite; row count and unique IDs verified.",
               paste("Mode:", quality$mode), paste("Rows:", quality_check$n),
               paste("Unique IDs:", quality_check$unique_ids),
               R.version.string, paste("DuckDB:", packageVersion("duckdb"))),
             file.path(out, "validation.txt"))
}
main()
