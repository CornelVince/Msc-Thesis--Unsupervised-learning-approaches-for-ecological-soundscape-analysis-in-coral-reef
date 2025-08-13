import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from umap import UMAP
from scipy.stats import pearsonr
import seaborn as sns
import difflib

# === Load data ===
acoustic_file = r"D:\new\Ilha Mocambique 2022 and selection for Marius\All_indices\merged_output_modified.csv"
df = pd.read_csv(acoustic_file)

# === Select indices ===
selected_indices = [
    "BackgroundNoise", "HighFreqCover", "LowFreqCover", "AcousticComplexity",
    "EntropyOfAverageSpectrum", "TemporalEntropy", "ClusterCount",
    "Ndsi", "Activity", "EventsPerSecond", "Snr"
]

# === Define Day and Night periods ===
def get_day_period(hour):
    if 6 <= hour < 17:
        return 'Day'
    else:
        return 'Night'

df['Period'] = df['Round_dwn_Time'].apply(get_day_period)

# === Filter for Day and Night ===
day_df = df[df['Period'] == 'Day']
night_df = df[df['Period'] == 'Night']

# === Group by site and average ===
day_grouped = day_df.groupby('location')[selected_indices].mean().reset_index()
night_grouped = night_df.groupby('location')[selected_indices].mean().reset_index()

# === Align common sites ===
common_sites = sorted(set(day_grouped['location']).intersection(set(night_grouped['location'])))
day_grouped = day_grouped[day_grouped['location'].isin(common_sites)].set_index('location').loc[common_sites]
night_grouped = night_grouped[night_grouped['location'].isin(common_sites)].set_index('location').loc[common_sites]
sites = common_sites

# === Standardize data ===
scaler = StandardScaler()
X_day = scaler.fit_transform(day_grouped[selected_indices])
X_night = scaler.fit_transform(night_grouped[selected_indices])

# === Combine and apply UMAP ===
X_combined = np.vstack([X_day, X_night])
umap_model = UMAP(n_components=2, random_state=42)
X_umap = umap_model.fit_transform(X_combined)

X_day_umap = X_umap[:len(sites)]
X_night_umap = X_umap[len(sites):]

# === Compute shift distances ===
site_shifts = np.linalg.norm(X_day_umap - X_night_umap, axis=1)
shift_df = pd.DataFrame({'Site': sites, 'ShiftDistance': site_shifts}).sort_values(by='ShiftDistance', ascending=False)

# === Plot site shifts in UMAP space ===
plt.figure(figsize=(13, 9))
for i, site in enumerate(sites):
    plt.scatter(*X_day_umap[i], marker='o', color='gold', edgecolor='black', label='Day' if i == 0 else "")
    plt.scatter(*X_night_umap[i], marker='^', color='steelblue', edgecolor='black', label='Night' if i == 0 else "")
    plt.text(*X_day_umap[i], f'{site}_day', fontsize=8, color='goldenrod')
    plt.text(*X_night_umap[i], f'{site}_night', fontsize=8, color='navy')
    plt.plot([X_day_umap[i, 0], X_night_umap[i, 0]], [X_day_umap[i, 1], X_night_umap[i, 1]], color='gray', linestyle='--', alpha=0.5)

plt.xlabel('UMAP1')
plt.ylabel('UMAP2')
plt.title('UMAP Projection: Day (Yellow) vs Night (Blue) per Site')
plt.legend()
plt.tight_layout()
plt.grid(True)
plt.show()

# === Plot shift distances sorted ===
sorted_sites = [site for _, site in sorted(zip(site_shifts, sites))]
sorted_shifts = sorted(site_shifts)

plt.figure(figsize=(12, 6))
plt.barh(sorted_sites, sorted_shifts, color='coral')
for i, shift in enumerate(sorted_shifts):
    plt.text(shift + 0.01, i, f"{shift:.2f}", va='center', fontsize=8)
plt.xlabel('Shift Distance (UMAP units)')
plt.ylabel('Site')
plt.title('Site Shift Distances Between Day and Night')
plt.tight_layout()
plt.show()

# === Top contributing indices by site ===
top_indices_y = []
top_indices_values = []
index_labels = []
site_ticks = []
site_labels = []

for i, site in enumerate(sorted_sites):
    site_diff = np.abs(day_grouped.loc[site] - night_grouped.loc[site])
    top_site_indices = site_diff.sort_values(ascending=False).head(3)
    for j, (idx, val) in enumerate(top_site_indices.items()):
        y_pos = 3 * i + j
        top_indices_y.append(y_pos)
        top_indices_values.append(val)
        index_labels.append(f"{idx}")
    site_ticks.append(3 * i + 1)
    site_labels.append(site)

plt.figure(figsize=(11,9))
plt.barh(top_indices_y, top_indices_values, color='skyblue', height=0.7)
for i in range(len(sorted_sites) - 1):
    plt.axhline(3 * (i + 1) - 0.5, color='gray', linestyle='--', linewidth=1, alpha=0.7, xmax=0.95)

plt.yticks(site_ticks, site_labels)
plt.xlabel('Absolute Difference')
plt.ylabel('Site')
plt.title('Top Contributing Indices per Site (Sorted by Day-Night Shift Distance)')
for y, val, label in zip(top_indices_y, top_indices_values, index_labels):
    plt.text(val + 0.01, y, f"{label}: {val:.2f}", va='center', fontsize=8, color='black')
plt.tight_layout()
plt.show()
