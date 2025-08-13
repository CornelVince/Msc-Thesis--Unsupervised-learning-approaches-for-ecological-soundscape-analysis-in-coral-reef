# Load required libraries
library(ggplot2)
library(reshape2)
library(dplyr)


setwd("D:/new/Ilha Mocambique 2022 and selection for Marius/36_L3/Logger indicesOutput01")

# Read the processed data
data <- read_csv("processed_merged_output_36_L3_01.Indices.csv")
# Set the file path
#file_path <- "D:/new/Ilha Mocambique 2022 and selection for Marius/3-10_L2/Logger indicesOutput00/merged_output_3-10_L2.Indices.csv"

# Read the CSV file
#data <- read.csv(file_path)

# Define the indices of interest
indices <- c("BackgroundNoise", "HighFreqCover", "LowFreqCover", "AcousticComplexity",   
             "EntropyOfAverageSpectrum", "TemporalEntropy", "ClusterCount", 
             "EntropyOfPeaksSpectrum", "Ndsi", "Activity", "EventsPerSecond", "Snr")

# Convert Time to a factor or date format (modify as needed)
data$hr_time <- as.factor(data$hr_time)  # Use as.Date(data$Time) if it's in a recognizable date format

# Melt the data for ggplot
data_melted <- melt(data, id.vars = "hr_time", measure.vars = indices)

# Aggregate data to compute median per time step
data_summary <- data_melted %>%
  group_by(hr_time, variable) %>%
  summarize(median_value = median(value, na.rm = TRUE))

# Create the line plot
p <- ggplot(data_summary, aes(x = hr_time, y = median_value, group = variable, color = variable)) +
  geom_line(size = 1) + 
  facet_wrap(~ variable, scales = "free_y") +  # Each index gets its own panel
  theme_bw() +
  theme(axis.text.x = element_text(angle = 90, hjust = 1, size = 8)) +
  labs(x = "Time", y = "Median Index", title = "Indices vs Time Line Graph")

# Save the plot
ggsave("Indices_vs_Time_LineGraph_hr_Time_36_L3_01.png", p, width = 12, height = 8, dpi = 300)

# Show the plot
print(p)

