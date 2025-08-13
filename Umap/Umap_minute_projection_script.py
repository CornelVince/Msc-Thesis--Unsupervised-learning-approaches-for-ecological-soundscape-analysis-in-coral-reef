# import pandas as pd
# import numpy as np
# import matplotlib.pyplot as plt
# import seaborn as sns
# from sklearn.preprocessing import StandardScaler
# from scipy.spatial.distance import pdist
# from scipy.cluster.hierarchy import linkage, dendrogram
# import umap

# # Load CSV file
# file_path = r"D:\new\Ilha Mocambique 2022 and selection for Marius\All_indices\merged_output_modified.csv"
# df = pd.read_csv(file_path)

# # Extract site and logger info
# df['Site'] = df['location'].str.extract(r'(\d+)').astype(int)
# df['Logger'] = df['Site'].apply(lambda x: 'L2' if x < 18 else 'L3')
# df['Site_ID'] = df['Site'].astype(str) + "_" + df['Logger']

# # Define site coordinates
# sites_coords = {
#     1: (-14.975753, 40.789889), 2: (-15.027353, 40.742367), 3: (-15.028369, 40.746789),
#     5: (-15.006325, 40.783511), 6: (-14.979575, 40.770258), 7: (-14.970619, 40.789711),
#     12: (-14.9361, 40.768533), 13: (-14.980667, 40.7888), 14: (-14.9949, 40.77885),
#     15: (-14.99455, 40.779333), 16: (-14.973833, 40.790967), 17: (-15.0806, 40.7591),
#     19: (-14.9829, 40.772683), 21: (-14.975367, 40.788567), 26: (-14.99465, 40.7791),
#     27: (-14.973067, 40.79015), 28: (-14.981567, 40.773433), 30: (-15.079533, 40.75965),
#     32: (-14.978867, 40.784517), 34: (-14.978383, 40.789783), 36: (-14.977483, 40.784483),
# }
# site_df = pd.DataFrame.from_dict(sites_coords, orient='index', columns=['lat', 'lon'])
# site_df['Site'] = site_df.index
# site_df['Logger'] = site_df['Site'].apply(lambda x: 'L2' if x < 18 else 'L3')
# site_df['Site_ID'] = site_df['Site'].astype(str) + "_" + site_df['Logger']

# # Create linkage matrix and dendrogram order
# coords = site_df[['lat', 'lon']].values
# linkage_matrix = linkage(pdist(coords), method='ward')
# dendro = dendrogram(linkage_matrix, labels=site_df['Site_ID'].values, orientation='left', no_plot=True)
# ordered_labels = dendro['ivl']

# # Filter and scale acoustic data
# df_umap = df[df['Site_ID'].isin(ordered_labels)].copy()
# #selected_indices = ["HighFreqCover", "ClusterCount", "Ndsi", "Activity", "EventsPerSecond"]
# selected_indices = [
#      "BackgroundNoise", "HighFreqCover", "LowFreqCover", "AcousticComplexity",
#     "EntropyOfAverageSpectrum", "TemporalEntropy", "ClusterCount",
#      "EntropyOfPeaksSpectrum", "Ndsi", "Activity", "EventsPerSecond", "Snr"
#  ]
# X_scaled = StandardScaler().fit_transform(df_umap[selected_indices])

# # Run UMAP
# reducer = umap.UMAP(n_neighbors=15, min_dist=0.1, random_state=42)
# embedding = reducer.fit_transform(X_scaled)
# df_umap['UMAP1'] = embedding[:, 0]
# df_umap['UMAP2'] = embedding[:, 1]
# df_umap['Site_ID'] = pd.Categorical(df_umap['Site_ID'], categories=ordered_labels, ordered=True)

# # Plot
# palette = sns.color_palette("Spectral", len(ordered_labels))
# color_map = dict(zip(ordered_labels, palette))
# fig, ( ax2) = plt.subplots( 2, figsize=(12,  
#                                         8 ), gridspec_kw={'width_ratios': [1, 2]})
# # dendrogram(linkage_matrix, labels=site_df['Site_ID'].values, orientation='left', ax=ax1)
# # ax1.set_title('Geographic Dendrogram')
# # ax1.set_xlabel('Distance')
# sns.scatterplot(data=df_umap, x='UMAP1', y='UMAP2', hue='Site_ID',
#                 palette=color_map, ax=ax2, s=15, alpha=0.8, legend=False)
# handles = [plt.Line2D([0], [0], marker='o', color='w', label=label,
#                       markerfacecolor=color_map[label], markersize=8)
#            for label in ordered_labels]
# ax2.legend(handles=handles, title='Site (Dendrogram Order)', bbox_to_anchor=(1.05, 1), loc='upper left')
# ax2.set_title('UMAP of Acoustic Indices')
# ax2.set_xlabel('UMAP1')
# ax2.set_ylabel('UMAP2')
# ax2.grid(True)
# plt.tight_layout()
# plt.show()

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
import umap
import matplotlib.cm as cm

# Load CSV file
file_path = r"D:\new\Ilha Mocambique 2022 and selection for Marius\All_indices\merged_output_modified.csv"
df = pd.read_csv(file_path)

# Extract site and logger info
df['Site'] = df['location'].str.extract(r'(\d+)').astype(int)
df['Logger'] = df['Site'].apply(lambda x: 'L2' if x < 18 else 'L3')
df['Site_ID'] = df['Site'].astype(str) + "_" + df['Logger']

# Filter and scale data
selected_indices = [
    "BackgroundNoise", "HighFreqCover", "LowFreqCover", "AcousticComplexity",
    "EntropyOfAverageSpectrum", "TemporalEntropy", "ClusterCount",
    "EntropyOfPeaksSpectrum", "Ndsi", "Activity", "EventsPerSecond", "Snr"
]
X_scaled = StandardScaler().fit_transform(df[selected_indices])

# UMAP projection
reducer = umap.UMAP(n_neighbors=15, min_dist=0.1, random_state=42)
embedding = reducer.fit_transform(X_scaled)
df['UMAP1'] = embedding[:, 0]
df['UMAP2'] = embedding[:, 1]

# Custom color mapping
unique_sites = df['Site_ID'].unique()
n_locs = len(unique_sites)
cmap = cm.get_cmap('plasma', n_locs)
custom_colors = {site: cmap(i / (n_locs - 1)) for i, site in enumerate(unique_sites)}

# UMAP plot
fig, ax = plt.subplots(figsize=(10, 6))
sns.scatterplot(data=df, x='UMAP1', y='UMAP2', hue='Site_ID',
                palette=custom_colors, s=20, alpha=0.8, legend=False)

# Custom legend
handles = [plt.Line2D([0], [0], marker='o', color='w', label=site,
                      markerfacecolor=custom_colors[site], markersize=7)
           for site in unique_sites]
ax.legend(handles=handles, title='Location', bbox_to_anchor=(1.02, 1), loc='upper left')

ax.set_title('UMAP of Acoustic Indices')
ax.set_xlabel('UMAP1')
ax.set_ylabel('UMAP2')
ax.grid(True)
plt.tight_layout()
plt.show()
