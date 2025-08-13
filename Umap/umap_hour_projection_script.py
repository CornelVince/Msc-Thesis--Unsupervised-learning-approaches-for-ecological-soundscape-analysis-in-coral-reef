import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from umap import UMAP
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.cm import ScalarMappable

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

# === Group by time (Round_dwn_Time) ===
grouped = df_clean.groupby(['Round_dwn_Time'])[selected_indices].mean().reset_index()

# === Standardize indices ===
scaler = StandardScaler()
X_scaled = scaler.fit_transform(grouped[selected_indices])

# === Apply UMAP ===
umap_model = UMAP(n_components=2, random_state=42)
X_umap = umap_model.fit_transform(X_scaled)

grouped['UMAP1'] = X_umap[:, 0]
grouped['UMAP2'] = X_umap[:, 1]

# === Create custom day-to-night color gradient ===
day_night_colors = [
    (0/23, "#000033"),   # Midnight
    (4/23, "#191970"),   # Before dawn
    (6/23, "#87CEEB"),   # Dawn - sky blue
    (12/23, "#FFFF99"),  # Midday - soft yellow
    (17/23, "#FFA500"),  # Dusk - orange
    (20/23, "#4B0082"),  # Night - indigo
    (23/23, "#000033")   # Midnight again
]
cmap = LinearSegmentedColormap.from_list("daynight", day_night_colors)

# === Normalize hour values and map colors ===
grouped['NormalizedHour'] = grouped['Round_dwn_Time'] / 23
grouped['Color'] = grouped['NormalizedHour'].apply(lambda h: cmap(h))

# === Plot with explicit axis ===
fig, ax = plt.subplots(figsize=(12, 8))
scatter = ax.scatter(grouped['UMAP1'], grouped['UMAP2'], 
                     c=grouped['NormalizedHour'], cmap=cmap, s=30,alpha=0.9)

# === Add colorbar to the axis ===
sm = ScalarMappable(cmap=cmap)
sm.set_array(grouped['NormalizedHour'])  # now provides array for reference
cbar = plt.colorbar(sm, ax=ax, ticks=np.linspace(0, 1, 24), aspect=40, pad=0.02)
cbar.ax.set_yticklabels(range(24))  # set 0–23 labels
cbar.set_label('Hour of Day', rotation=270, labelpad=15)

# === Finalize plot ===
ax.set_title('UMAP of Acoustic Indices Colored by Time of Day (0–23h)')
ax.set_xlabel('UMAP1')
ax.set_ylabel('UMAP2')
ax.grid(True)
plt.tight_layout()
plt.show()

