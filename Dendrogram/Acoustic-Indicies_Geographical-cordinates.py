import pandas as pd
import numpy as np
from scipy.spatial.distance import pdist, squareform
from scipy.cluster.hierarchy import linkage, dendrogram
from scipy.stats import pearsonr
from sklearn.decomposition import PCA
from scipy.spatial import procrustes
import matplotlib.pyplot as plt

# --- Load Data ---
indices_file = r"D:\new\Ilha Mocambique 2022 and selection for Marius\All_indices\merged_output_modified.csv"
coords_file = r"C:\Users\DELL\Documents\MER\Semester 4\Scripts\Location.csv"

df_indices = pd.read_csv(indices_file)
df_coords = pd.read_csv(coords_file)

# Extract numeric site ID from location string like '3_L2'
df_indices['site'] = df_indices['location'].str.extract(r'(\d+)', expand=False).astype(int)
# Extract numeric site ID from coordinate labels like '1_L2'
df_coords['site'] = df_coords['site'].astype(str).str.extract(r'(\d+)', expand=False).astype(int)


# --- Selected indices ---
indices = [
    "BackgroundNoise", "HighFreqCover", "LowFreqCover", "AcousticComplexity",
    "EntropyOfAverageSpectrum", "TemporalEntropy", "ClusterCount", "EntropyOfPeaksSpectrum",
    "Ndsi", "Activity", "EventsPerSecond", "Snr"
]

# --- Filter valid rows and group ---
df_clean = df_indices[indices + ['site']].dropna()
acoustic_by_site = df_clean.groupby('site')[indices].mean()

# Coordinates indexed by site
coords_by_site = df_coords.set_index('site')[['Latitude', 'Longitude']]

# --- Align datasets ---
common_sites = acoustic_by_site.index.intersection(coords_by_site.index)
acoustic_by_site = acoustic_by_site.loc[common_sites]
coords_by_site = coords_by_site.loc[common_sites]

print("✅ Number of acoustic sites:", acoustic_by_site.shape[0])
print("✅ Number of coordinate sites:", coords_by_site.shape[0])
print("✅ Common sites:", len(common_sites))

if len(common_sites) < 2:
    raise ValueError("❌ Not enough common sites with complete data for Mantel test.")

# --- Distance matrices ---
dist_acoustic = squareform(pdist(acoustic_by_site, metric='euclidean'))
dist_coords = squareform(pdist(coords_by_site, metric='euclidean'))

# --- Mantel Test (simple Pearson version) ---
def mantel_test(dist1, dist2):
    mask = np.triu(np.ones(dist1.shape), k=1).astype(bool)
    d1_flat = dist1[mask]
    d2_flat = dist2[mask]
    if len(d1_flat) < 2:
        raise ValueError("❌ Not enough pairwise distances for Mantel test.")
    r, p = pearsonr(d1_flat, d2_flat)
    return r, p

mantel_r, mantel_p = mantel_test(dist_acoustic, dist_coords)

# --- Procrustes Analysis via PCA ---
pca = PCA(n_components=2)
X1 = pca.fit_transform(acoustic_by_site)
X2 = pca.fit_transform(coords_by_site)

m_squared, X1_fit, X2_fit = procrustes(X1, X2)

# --- Output Results ---
print(f"\n🔁 Mantel test:")
print(f" - Correlation (r): {mantel_r:.4f}")
print(f" - P-value: {mantel_p:.4f}")

print(f"\n🔁 Procrustes analysis:")
#print(f" - Procrustes distance (m²): {m_squared:.4f}")

# --- Dendrograms ---
linkage_acoustic = linkage(pdist(acoustic_by_site), method='ward')
linkage_coords = linkage(pdist(coords_by_site), method='ward')

fig, axes = plt.subplots(1, 2, figsize=(16, 6))
# Create labels with ★ for Logger 3
label_map = {}
for site in acoustic_by_site.index:
    # Find the original full 'location' for this site
    matching_locations = df_indices[df_indices['site'] == site]['location'].unique()
    if len(matching_locations) > 0:
        full_label = matching_locations[0]
        if 'L3' in full_label:
            label_map[site] = f"{site}★"
        else:
            label_map[site] = f"{site}"
    else:
        label_map[site] = f"{site}"  # fallback


labels = [label_map[s] for s in acoustic_by_site.index]
dendrogram(linkage_acoustic, labels=labels, ax=axes[0])
axes[0].set_title("Dendrogram: Acoustic Indices")
axes[0].tick_params(axis='x', rotation=90)
axes[0].set_ylabel("Distance")
axes[0].set_xlabel("Sites")

dendrogram(linkage_coords, labels=labels, ax=axes[1])
axes[1].set_title("Dendrogram: Geographic Coordinates")
axes[1].tick_params(axis='x', rotation=90)
axes[1].set_ylabel(" ")
axes[1].set_xlabel("Sites")
plt.tight_layout()
# --- Add Mantel test output as text on the right side ---
fig.text(0.77, 0.75, "Mantel test output:", fontsize=12, fontweight='bold')
fig.text(0.77, 0.70, f"Correlation (r): {mantel_r:.4f}", fontsize=11)
fig.text(0.77, 0.66, f"P-value: {mantel_p:.4f}", fontsize=11)
#fig.text(0.5, 0.01, "★ = Logger 3 (L3)  |   (no symbol) = Logger 2 (L2)", ha='center', fontsize=11)


plt.show()
