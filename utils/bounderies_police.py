import re
from pathlib import Path

import geopandas as gpd

from app.categories import POLICE_FORCE_MAP

output_path = Path("data") / "police_force_areas_2024.geojson"
output_path.parent.mkdir(parents=True, exist_ok=True)


boundaries = gpd.read_file("PFA_DEC_2024_EW_BFC.geojson")


def normalize_name(value):
    return re.sub(r"[^a-z0-9]", "", str(value).casefold())


name_to_stats_19 = {
    normalize_name(name): code for code, name in POLICE_FORCE_MAP.items()
}
name_to_stats_19.update(
    {
        normalize_name("London, City of"): 48,
        normalize_name("Devon & Cornwall"): 50,
    }
)
print(boundaries["PFA24NM"])

boundaries["police_force"] = boundaries["PFA24NM"].map(
    lambda name: name_to_stats_19.get(normalize_name(name))
)

if boundaries.crs is None:
    raise ValueError("Boundary GeoJSON has no CRS defined")

police_boundaries = boundaries.to_crs("EPSG:4326")

export = police_boundaries[["police_force","geometry"]]

export.to_file(output_path,driver="GeoJSON")

print("Saved !")
