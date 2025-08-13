import pandas as pd
import numpy as np
import difflib
from scipy.spatial.distance import pdist, squareform
from scipy.cluster.hierarchy import linkage, dendrogram
from scipy.stats import pearsonr
import matplotlib.pyplot as plt

# === Load data ===
indices_file = r"D:\new\Ilha Mocambique 2022 and selection for Marius\All_indices\merged_output_modified.csv"
fish_file = r"C:\Users\DELL\Documents\MER\Semester 4\Scripts\Species Richness.xlsx"

df_indices = pd.read_csv(indices_file)
df_fish = pd.read_excel(fish_file)

# === Extract site numbers ===
df_indices['site'] = df_indices['location'].str.extract(r'(\d+)', expand=False).astype(int)
df_fish['site'] = df_fish['Sites'].astype(str).str.extract(r'(\d+)', expand=False).astype(int)

# === Rename fish columns ===
df_fish = df_fish.rename(columns={
    'Richnnes of known fish species': 'known_fish_richness',
    'Richnnes of all fish species': 'all_fish_richness',
    'Sound Richness': 'sound_richness',
    'Sound abundance': 'sound_abundance',
})
reef_col_guess = difflib.get_close_matches("Photogrammetry-Contour Smoothing Ratio (MovAvg100 / Original)", df_fish.columns, n=1)
if reef_col_guess:
    df_fish = df_fish.rename(columns={reef_col_guess[0]: 'reef_complexity'})

# === Acoustic indices ===
indices = [
    "BackgroundNoise", "HighFreqCover", "LowFreqCover", "AcousticComplexity",
    "EntropyOfAverageSpectrum", "TemporalEntropy", "ClusterCount", "EntropyOfPeaksSpectrum",
    "Ndsi", "Activity", "EventsPerSecond", "Snr"
]

# === Aggregate and align data ===
df_acoustic = df_indices[indices + ['site']].dropna().groupby('site').mean()
df_fish_clean = df_fish.set_index('site')
common_sites = df_acoustic.index.intersection(df_fish_clean.index)
df_acoustic = df_acoustic.loc[common_sites]
df_fish_clean = df_fish_clean.loc[common_sites]

# === Add ★ for Logger 3 ===
site_label_map = {}
for site in df_acoustic.index:
    loc_values = df_indices[df_indices['site'] == site]['location'].unique()
    label = f"{site}"
    if any("L3" in loc for loc in loc_values):
        label += "★"
    site_label_map[site] = label

# === Mantel test ===
def mantel_test(dist1, dist2):
    mat1 = squareform(dist1)
    mat2 = squareform(dist2)
    mask = np.triu(np.ones(mat1.shape), k=1).astype(bool)
    return pearsonr(mat1[mask], mat2[mask])

# === Variables to compare ===
variables = [
    ('Known Fish Richness', 'known_fish_richness'),
    ('All Fish Richness', 'all_fish_richness'),
    ('Sound Richness', 'sound_richness'),
    ('Sound Abundance', 'sound_abundance'),
    ('Reef Complexity', 'reef_complexity')
]

# === Prepare plot grid (3 columns x 2 rows) ===
fig, axes = plt.subplots(2, 3, figsize=(24, 10))  # Not sharing y-axis
axes = axes.flatten()

# === Acoustic dendrogram (axes[0]) ===
dist_acoustic = pdist(df_acoustic)
link_acoustic = linkage(dist_acoustic, method='ward')
labels_acoustic = [site_label_map[site] for site in df_acoustic.index]

dendrogram(link_acoustic, labels=labels_acoustic, ax=axes[0])
axes[0].set_title("Acoustic Indices")
axes[0].set_ylabel("Distance")
axes[0].set_xlabel("Sites")
axes[0].tick_params(axis='x', labelrotation=90)
for lbl in axes[0].get_xticklabels():
    lbl.set_horizontalalignment('right')

# === Fill remaining plots ===
for plot_index, (title, col) in enumerate(variables, start=1):
    ax = axes[plot_index]
    df_target = df_fish_clean[[col]].dropna()
    aligned_sites = df_acoustic.index.intersection(df_target.index)

    if len(aligned_sites) < 3:
        ax.set_title(f"{title}\n(Insufficient data)")
        ax.axis('off')
        continue

    acoustic = df_acoustic.loc[aligned_sites]
    target = df_target.loc[aligned_sites]

    dist_target = pdist(target)
    link_target = linkage(dist_target, method='ward')
    labels_target = [site_label_map[site] for site in target.index]

    dendrogram(link_target, labels=labels_target, ax=ax)
    ax.set_title(title)
    ax.set_ylabel("Distance")
    ax.set_xlabel("Sites")
    ax.tick_params(axis='x', labelrotation=90)
    for lbl in ax.get_xticklabels():
        lbl.set_horizontalalignment('right')

    # Mantel annotation
    dist_acoustic_aligned = pdist(acoustic)
    r, p = mantel_test(dist_acoustic_aligned, dist_target)
    ax.text(0.05, 0.95, f"r = {r:.2f}\np = {p:.4f}", transform=ax.transAxes,
            fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.5))

# === Final adjustments ===
fig.suptitle("Dendrogram Comparison: Acoustic Indices vs Ecological Metrics", fontsize=16)
plt.subplots_adjust(left=0.06, right=0.96, top=0.9, bottom=0.1, wspace=0.4, hspace=0.6)
plt.show()
