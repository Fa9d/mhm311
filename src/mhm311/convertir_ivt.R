library(canivt)
setwd("C:/Dev/mhm311/data/externe")
files <- list.files(pattern = "\\.ivt$")
for (f in files) {
  sortie <- sub("\\.ivt$", ".parquet", f)
  ivt_write_parquet(f, sortie)
  cat("Converti:", sortie, "\n")
}
