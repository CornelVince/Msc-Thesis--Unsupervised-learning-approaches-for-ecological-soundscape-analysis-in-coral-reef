import pandas as pd
from sklearn.preprocessing import StandardScaler
from umap import UMAP
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import seaborn as sns

# === Load dataset ===
file_path = r"D:\new\Ilha Mocambique 2022 and selection for Marius\All_indices\merged_output_modified.csv"
df = pd.read_csv(file_path)

# === Select indices ===
selected_indices = [
    "BackgroundNoise", "HighFreqCover", "LowFreqCover", "AcousticComplexity",
    "EntropyOfAverageSpectrum", "TemporalEntropy", "ClusterCount",
    "EntropyOfPeaksSpectrum", "Ndsi", "Activity", "EventsPerSecond", "Snr"
]

# === Drop missing values ===
df_clean = df.dropna(subset=selected_indices + ['location', 'Round_dwn_Time'])

# === Group by location and hour ===
grouped = df_clean.groupby(['location', 'Round_dwn_Time'])[selected_indices].mean().reset_index()

# === Standardize indices ===
scaler = StandardScaler()
X_scaled = scaler.fit_transform(grouped[selected_indices])

# === Apply UMAP ===
umap_model = UMAP(n_components=2, random_state=42)
X_umap = umap_model.fit_transform(X_scaled)

grouped['UMAP1'] = X_umap[:, 0]
grouped['UMAP2'] = X_umap[:, 1]

# === Assign color gradient to locations ===
unique_locations = sorted(grouped['location'].unique())
n_locs = len(unique_locations)
cmap = cm.get_cmap('plasma', n_locs)  # use 'viridis', 'plasma', 'coolwarm', etc.

location_colors = {
    loc: cmap(i / (n_locs - 1)) for i, loc in enumerate(unique_locations)
}

# === Plot ===
plt.figure(figsize=(12, 8))
for loc in unique_locations:
    subset = grouped[grouped['location'] == loc]
    plt.scatter(subset['UMAP1'], subset['UMAP2'], 
                color=location_colors[loc], label=loc, s=10, alpha=0.7)

# === Custom legend ===
handles = [
    plt.Line2D([0], [0], marker='o', color='w', label=loc,
               markerfacecolor=location_colors[loc], markersize=7)
    for loc in unique_locations
]
plt.legend(
    handles=handles,
    title='Location',
    bbox_to_anchor=(1.02, 1),
    loc='upper left',
    borderaxespad=0
)

plt.title('UMAP of  Acoustic Indices per Location per Minute')
plt.xlabel('UMAP1')
plt.ylabel('UMAP2')
plt.grid(True)
plt.tight_layout(rect=[0, 0, 0.85, 1])  # Leave space for legend
plt.show()