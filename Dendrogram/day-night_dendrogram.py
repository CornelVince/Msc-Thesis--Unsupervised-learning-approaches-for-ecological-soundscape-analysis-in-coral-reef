import pandas as pd
import scipy.cluster.hierarchy as sch
import matplotlib.pyplot as plt

# --- Load data ---
input_file = r"D:\new\Ilha Mocambique 2022 and selection for Marius\All_indices\merged_output_modified.csv"
df = pd.read_csv(input_file)

# --- Ensure Round_dwn_Time is integer hour ---
df['Round_dwn_Time'] = df['Round_dwn_Time'].astype(int)

# --- Define acoustic indices ---
indices = [
    "BackgroundNoise", "HighFreqCover", "LowFreqCover", "AcousticComplexity",
    "EntropyOfAverageSpectrum", "TemporalEntropy", "ClusterCount", "EntropyOfPeaksSpectrum",
    "Ndsi", "Activity", "EventsPerSecond", "Snr"
]

# --- Group by hour of day ---
grouped_time_df = df.groupby("Round_dwn_Time")[indices].mean().dropna()

# --- Perform hierarchical clustering ---
linked_time = sch.linkage(grouped_time_df, method='ward')

# --- Plot dendrogram ---
fig, ax = plt.subplots(figsize=(14, 6))
dn = sch.dendrogram(
    linked_time,
    labels=grouped_time_df.index.astype(str).tolist(),
    leaf_rotation=90,
    leaf_font_size=10,
    ax=ax
)

plt.title("Hierarchical Clustering Dendrogram by Hour (Day, Night, Dawn, Dusk)")
plt.xlabel("Time of the Day (Hour)")
plt.ylabel("Distance")

# --- Define time categories and colors ---
def get_time_category(hour):
    if 4 <= hour < 6:
        return 'Dawn'
    elif 6 <= hour < 17:
        return 'Day'
    elif 17 <= hour < 19:
        return 'Dusk'
    else:
        return 'Night'

time_colors = {
    'Dawn': 'cyan',
    'Day': 'gold',
    'Dusk': 'orange',
    'Night': 'navy'
}

# --- Color x-axis labels based on hour ---
for label in ax.get_xticklabels():
    text = label.get_text()
    try:
        hour = int(text)
        category = get_time_category(hour)
        label.set_color(time_colors[category])
        label.set_fontweight('bold')
    except:
        continue

# --- Legend for time categories ---
legend_handles = [
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=time_colors['Day'], markersize=10, label='Day (6–17 hr)'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=time_colors['Night'], markersize=10, label='Night (19–3 hr)'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=time_colors['Dawn'], markersize=10, label='Dawn (4–6 hr)'),
    plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=time_colors['Dusk'], markersize=10, label='Dusk (17–19 hr)')
]

legend = ax.legend(
    handles=legend_handles,
    title='Time of Day',
    loc='upper right',
    bbox_to_anchor=(1.3, 1),
    frameon=False
)

# --- Add note about time classification ---
plt.text(
    1.1, 0.72,
    'Source:timeanddate.com/sun/@345947',
    transform=ax.transAxes,
    ha='left',
    va='top',
    fontsize=8,
    color='gray',
    style='italic'
)

plt.tight_layout()
plt.show()