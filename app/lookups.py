import geopandas as gpd
from categories import POLICE_FORCE_MAP
from shapely.geometry import Point


def lookup_police(lat: float, lng: float, police_boundaries: gpd.GeoDataFrame):
    point = Point(lng, lat)
    matches = (
        police_boundaries.loc[police_boundaries.geometry.covers(point), "police_force"]
        .dropna()
        .unique()
    )
    if len(matches) == 1:
        code = int(matches[0])
        force_name = POLICE_FORCE_MAP.get(code)
        return force_name
    elif len(matches) == 0:
        return None
    else:
        return matches.tolist()


def lookup_locals(lat: float, lng: float, local_boundary: gpd.GeoDataFrame):
    point = Point(lng, lat)
    matches = (
        local_boundary.loc[
            local_boundary.geometry.covers(point), ["LAD24CD", "LAD24NM"]
        ]
        .dropna()
        .drop_duplicates()
    )
    if len(matches) == 0:
        return None
    elif len(matches) > 1:
        raise ValueError("Please choose a more precise point !")
    else:
        row = matches.iloc[0]
        return row["LAD24CD"], row["LAD24NM"]
