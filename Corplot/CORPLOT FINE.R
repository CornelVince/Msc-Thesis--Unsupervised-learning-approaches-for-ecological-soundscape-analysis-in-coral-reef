# Load required packages
library(corrplot)
library(readr)

# Set working directory
setwd("D:/new/Ilha Mocambique 2022 and selection for Marius/36_L3/Logger indicesOutput01")

# Read the processed data
df <- read_csv("processed_merged_output_36_L3_01.Indices.csv")

# Select relevant columns
selected_indices <- c("BackgroundNoise", "HighFreqCover", "LowFreqCover", 
                      "AcousticComplexity", "EntropyOfAverageSpectrum", 
                      "TemporalEntropy", "ClusterCount", "EntropyOfPeaksSpectrum", 
                      "Ndsi", "Activity", "EventsPerSecond", "Snr")

# Check if all columns exist in the dataframe
missing_cols <- setdiff(selected_indices, colnames(df))
if(length(missing_cols) > 0) {
  stop(paste("Missing columns:", paste(missing_cols, collapse = ", ")))
}

# Subset the data
cor_data <- df[, selected_indices]

# Calculate correlation matrix
cor_matrix <- cor(cor_data, use = "complete.obs")

# Create correlation plot
pdf("AcousticIndices_CorrelationPlot_36_L3_01.pdf", width = 12, height = 10)
corrplot(cor_matrix, method = "color", type = "upper",
         tl.col = "black", tl.srt = 45,
         addCoef.col = "black", number.cex = 0.7,
         mar = c(0,0,2,0),
         title = "Correlation Between Acoustic Indices")
dev.off()

