import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.io.img_tiles as cimgt
import xyzservices.providers as xyz
from geopy.distance import geodesic
from matplotlib.patches import Rectangle

# --- Site Coordinates ---
sites = {
    1: (-14.975753, 40.789889),
    2: (-15.027353, 40.742367),
    3: (-15.028369, 40.746789),
    5: (-15.006325, 40.783511),
    6: (-14.979575, 40.770258),
    7: (-14.970619, 40.789711),
    12: (-14.9361, 40.768533),
    13: (-14.980667, 40.7888),
    14: (-14.9949, 40.77885),
    15: (-14.99455, 40.779333),
    16: (-14.973833, 40.790967),
    17: (-15.0806, 40.7591),
    19: (-14.9829, 40.772683),
    21: (-14.975367, 40.788567),
    26: (-14.99465, 40.7791),
    27: (-14.973067, 40.79015),
    28: (-14.981567, 40.773433),
    30: (-15.079533, 40.75965),
    32: (-14.978867, 40.784517),
    34: (-14.978383, 40.789783),
    36: (-14.977483, 40.784483),
}

# --- Initial Region Definitions ---
regions = {
    "A": {"sites": [6, 19, 28, 5, 26, 14, 15], "label": "A", "color": "lightsalmon"},
    "B": {"sites": [1,7, 13, 16, 21, 27, 32, 34, 36], "label": "B", "color": "gold"},
    "C": {"sites": [2, 3], "label": "C", "color": "limegreen"},
    "D": {"sites": [17, 30], "label": "D", "color": "mediumseagreen"},
}

# Assign ungrouped sites to nearest region (excluding 12)
grouped = set(sum([r["sites"] for r in regions.values()], []))
ungrouped = [sid for sid in sites if sid not in grouped and sid != 12]

for sid in ungrouped:
    site_coord = sites[sid]
    min_dist = float("inf")
    closest_region = None
    for region, data in regions.items():
        region_coords = [sites[s] for s in data["sites"]]
        dist = min(geodesic(site_coord, rc).km for rc in region_coords)
        if dist < min_dist:
            min_dist = dist
            closest_region = region
    regions[closest_region]["sites"].append(sid)

# --- Map Setup ---
provider = xyz.Esri.WorldImagery
tiler = cimgt.OSM()
crs = tiler.crs

fig = plt.figure(figsize=(22, 16))

# --- Main Map (Larger & Centered) ---
main_ax = fig.add_axes([0.25, 0.23, 0.5, 0.55], projection=crs)
main_ax.add_image(tiler, 13)
main_ax.set_extent([40.6, 40.91, -15.09, -14.91], crs=ccrs.PlateCarree())
main_ax.set_title("Study Area in Mozambique", fontsize=17, weight='bold')

# Coordinate grid
gl = main_ax.gridlines(draw_labels=True, linestyle='--', color='white', alpha=0.5)
gl.top_labels = False
gl.right_labels = False
gl.xlabel_style = {'size': 10}
gl.ylabel_style = {'size': 10}

# Plot all sites (label only site 12)
for sid, (lat, lon) in sites.items():
    main_ax.plot(lon, lat, marker='o', color='cyan', markersize=4, transform=ccrs.PlateCarree())
    if sid == 12:
        main_ax.text(lon + 0.002, lat + 0.002, f"{sid}", fontsize=9, color='white', transform=ccrs.PlateCarree())

# --- Inset Map Positions (Closer to Main Map & Bigger) ---
inset_positions = {
    "A": [0.005, 0.5, 0.28, 0.33],  # Shifted left, still wide
    "B": [0.68, 0.5, 0.2, 0.27],
    "C": [0.005, 0.15,0.2,0.27],
    "D": [0.685, 0.15,0.2, 0.27],
}
for letter, region in regions.items():
    ax = fig.add_axes(inset_positions[letter], projection=crs)
    ax.add_image(tiler, 14)

    lats = [sites[s][0] for s in region["sites"]]
    lons = [sites[s][1] for s in region["sites"]]
    # buffer = 0.003
    buffer = 0.008 if letter in ["A", "C"] else 0.003

    ax.set_extent([min(lons)-buffer, max(lons)+buffer, min(lats)-buffer, max(lats)+buffer], crs=ccrs.PlateCarree())

    for sid in region["sites"]:
        lat, lon = sites[sid]
        ax.plot(lon, lat, '^', color='magenta', markersize=6, transform=ccrs.PlateCarree())
        ax.text(lon + 0.0008, lat + 0.0008, str(sid), fontsize=8, color='white', transform=ccrs.PlateCarree())

    ax.set_title(region["label"], fontsize=10, fontweight='bold', backgroundcolor='white')

    for letter, region in regions.items():
        lats = [sites[s][0] for s in region["sites"]]
        lons = [sites[s][1] for s in region["sites"]]
        buffer = 0.001 if letter in ["A", "B"] else 0.005
        min_lon, max_lon = min(lons) - buffer, max(lons) + buffer
        min_lat, max_lat = min(lats) - buffer, max(lats) + buffer
        rect = Rectangle((min_lon, min_lat), max_lon - min_lon, max_lat - min_lat,
                     linewidth=2, edgecolor='white', facecolor='none',
                     transform=ccrs.PlateCarree(), zorder=5)
        main_ax.add_patch(rect)
        main_ax.text(min_lon, max_lat + 0.001, f"{letter}", fontsize=12, weight='bold',
                 color='white', transform=ccrs.PlateCarree())

plt.tight_layout()
plt.show()
