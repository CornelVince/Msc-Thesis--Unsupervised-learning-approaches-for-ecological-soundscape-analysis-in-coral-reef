import pandas as pd
import numpy as np
import difflib
import matplotlib.pyplot as plt
from scipy.spatial.distance import pdist, squareform
from scipy.cluster.hierarchy import linkage, dendrogram
from scipy.stats import pearsonr

# === Load data ===
indices_file = r"D:\new\Ilha Mocambique 2022 and selection for Marius\All_indices\merged_output_modified.csv"
fish_file = r"C:\Users\DELL\Documents\MER\Semester 4\Scripts\Species Richness.xlsx"

df_indices = pd.read_csv(indices_file)
df_fish = pd.read_excel(fish_file)

# === Preprocessing ===
df_indices['site'] = df_indices['location'].str.extract(r'(\d+)', expand=False).astype(int)
df_fish['site'] = df_fish['Sites'].astype(str).str.extract(r'(\d+)', expand=False).astype(int)

df_fish.rename(columns={
    'Richnnes of known fish species': 'known_fish_richness',
    'Richnnes of all fish species': 'all_fish_richness',
    'Sound Richness': 'sound_richness',
    'Sound abundance': 'sound_abundance'
}, inplace=True)

reef_col = difflib.get_close_matches(
    "Photogrammetry-Contour Smoothing Ratio (MovAvg100 / Original)",
    df_fish.columns, n=1
)
if reef_col:
    df_fish.rename(columns={reef_col[0]: 'reef_complexity'}, inplace=True)

ecological_vars = [
    'known_fish_richness', 'all_fish_richness',
    'sound_richness', 'sound_abundance', 'reef_complexity'
]

acoustic_indices = [
    "BackgroundNoise", "HighFreqCover", "LowFreqCover", "AcousticComplexity",
    "EntropyOfAverageSpectrum", "TemporalEntropy", "ClusterCount",
    "EntropyOfPeaksSpectrum", "Ndsi", "Activity", "EventsPerSecond", "Snr"
]

# === Mantel test function ===
def mantel_test(dist1, dist2):
    mat1 = squareform(dist1)
    mat2 = squareform(dist2)
    mask = np.triu(np.ones(mat1.shape), k=1).astype(bool)
    return pearsonr(mat1[mask], mat2[mask])

# === Time conditions ===
df_indices['Round_dwn_Time'] = pd.to_numeric(df_indices['Round_dwn_Time'], errors='coerce')
day_condition = lambda x: 6 <= x < 17
night_condition = lambda x: (x >= 19 or x < 4)

def compute_group(condition):
    df = df_indices[df_indices['Round_dwn_Time'].apply(condition)]
    return df.groupby('site')[acoustic_indices].mean().dropna()

df_day = compute_group(day_condition)
df_night = compute_group(night_condition)
common_sites = df_day.index.intersection(df_night.index)
df_day_night_diff = df_day.loc[common_sites] - df_night.loc[common_sites]

# === Ecological data aligned ===
df_fish.set_index('site', inplace=True)
ecological_data = df_fish.loc[common_sites, ecological_vars].dropna()

# === Mantel tests and linkage results ===
results = {}
for label, df_acoustic in [('Day', df_day), ('Night', df_night), ('Day-Night Difference', df_day_night_diff)]:
    acoustic_dist = pdist(df_acoustic.loc[common_sites])
    acoustic_linkage = linkage(acoustic_dist, method='ward')
    results[label] = {'acoustic_linkage': acoustic_linkage, 'mantel': {}}

    for var in ecological_vars:
        eco_vector = ecological_data[var].dropna()
        aligned_sites = eco_vector.index.intersection(df_acoustic.index)
        if len(aligned_sites) < 3:
            continue
        acoustic_dist_aligned = pdist(df_acoustic.loc[aligned_sites])
        eco_dist = pdist(eco_vector.loc[aligned_sites].values.reshape(-1, 1))
        r, p = mantel_test(acoustic_dist_aligned, eco_dist)
        results[label]['mantel'][var] = (r, p)

# === Label map for ★ on L3 ===
site_label_map = {}
for site in df_indices['site'].unique():
    locs = df_indices[df_indices['site'] == site]['location'].unique()
    label = f"{site}"
    if any("L3" in loc for loc in locs):
        label += "★"
    site_label_map[site] = label

# === Plotting ===
fig, axes = plt.subplots(3, len(ecological_vars) + 1, figsize=(17, 7.5))
conditions = list(results.keys())

for row_idx, condition in enumerate(conditions):
    # Get acoustic matrix used for linkage
    if condition == 'Day':
        df_acoustic = df_day
    elif condition == 'Night':
        df_acoustic = df_night
    else:
        df_acoustic = df_day_night_diff

    # Acoustic dendrogram
    ax = axes[row_idx, 0]
    acoustic_labels = [site_label_map[s] for s in df_acoustic.index]
    dendrogram(results[condition]['acoustic_linkage'], labels=acoustic_labels, ax=ax)
    
    if row_idx == 0:
        ax.set_title("Acoustic", fontsize=10)
    ax.set_ylabel("Distance", fontsize=9)
    if row_idx == 2:
        ax.set_xlabel("Sites", fontsize=9)
    ax.tick_params(axis='x', labelsize=7, rotation=90)

    # Ecological dendrograms
    for col_idx, var in enumerate(ecological_vars):
        ax = axes[row_idx, col_idx + 1]
        data = ecological_data[[var]].dropna()
        aligned_sites = df_acoustic.index.intersection(data.index)

        if len(aligned_sites) < 3 or var not in results[condition]['mantel']:
            ax.axis('off')
            if row_idx == 0:
                ax.set_title(var.replace('_', ' ').title(), fontsize=10)
            continue

        dist = pdist(data.loc[aligned_sites])
        link = linkage(dist, method='ward')
        labels = [site_label_map[s] for s in aligned_sites]
        dendrogram(link, labels=labels, ax=ax)

        if row_idx == 0:
            ax.set_title(var.replace('_', ' ').title(), fontsize=10)

        ax.set_ylabel("", fontsize=9)
        if row_idx == 2:
            ax.set_xlabel("Sites", fontsize=9)
        ax.tick_params(axis='x', labelsize=7, rotation=90)

        r, p = results[condition]['mantel'][var]
        ax.text(0.5, 0.88, f"r = {r:.2f}, p = {p:.4f}",
                transform=ax.transAxes,
                fontsize=8, ha='center', va='top',
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.6))

# === Layout ===
plt.tight_layout(h_pad=5.0)
plt.suptitle("Comparison of Acoustic and Ecological Dendrograms with Mantel r/p", fontsize=14, y=1.04)
plt.subplots_adjust(top=0.92)
plt.show()
