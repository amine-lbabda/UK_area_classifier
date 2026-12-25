from urllib.parse import urlencode

import folium
import geopandas as gpd
import pandas as pd
import plotly.express as px
import streamlit as st
from constants import *
from folium.plugins import HeatMap
from streamlit_folium import st_folium

from app.utils.format_number import format_number

st.set_page_config(
    page_title="UK collision dashboard",
    page_icon=":material/dashboard:",
    layout="wide",
)

st.title("UK collision dashboard")


CARTO_API_KEY = st.secrets["carto"]["api_key"]

tile_url = (
    "https://basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}.png?"
    + urlencode({"key": CARTO_API_KEY})
)

@st.cache_data
def load_data():
    return pd.read_csv(PATH_DATA)


@st.cache_data
def load_ward_collisions():
    return pd.read_csv(WARD_DATA)


@st.cache_resource
def load_lad_boundaries():
    lads = gpd.read_file(LAD_FILE).to_crs("EPSG:4326")
    return lads


@st.cache_data
def load_lad_names():
    lads = gpd.read_file(LAD_FILE)
    return lads[["LAD24CD", "LAD24NM"]]


@st.cache_data
def prepare_dashboard_data(data, lad_lookup):
    dashboard_data = data.copy()
    dashboard_data["Authority"] = (
        dashboard_data["local_authority_ons_district"]
        .astype("string")
        .map(lad_lookup)
    )
    dashboard_data["Authority"] = dashboard_data["Authority"].fillna(
        dashboard_data["local_authority_ons_district"].astype("string")
    )
    dashboard_data["Area"] = dashboard_data["urban_or_rural_area"].map(
        {1: "Urban", 2: "Rural"}
    )
    dashboard_data["Severity"] = dashboard_data["collision_severity"].map(
        {1: "Fatal", 2: "Serious", 3: "Slight"}
    )
    dashboard_data["Year"] = pd.to_datetime(
        dashboard_data["date"], dayfirst=True, errors="coerce"
    ).dt.year
    return dashboard_data


data = load_data()
wards = load_ward_collisions()
lad_boundaries = load_lad_boundaries()
lad_names = load_lad_names()
lad_lookup = lad_boundaries.set_index("LAD24CD")["LAD24NM"]

dashboard_data = prepare_dashboard_data(data, lad_lookup.to_dict())

filtered_data = dashboard_data.copy()
with st.sidebar:
    st.header("Filters")
    years = ["All"] + sorted(wards["collision_year"].astype(str).unique())

    selected_year = st.selectbox("Year", years)
    selected_area = st.selectbox(
        "Area type",
        ["All", "Urban", "Rural"],
    )

    authority_options = (
        dashboard_data["Authority"].dropna().astype(str).sort_values().unique().tolist()
    )
    selected_authority = st.selectbox(
        "Authority",
        ["All", *authority_options],
    )

if selected_area != "All":
    filtered_data = filtered_data[filtered_data["Area"].eq(selected_area)]

if selected_authority != "All":
    filtered_data = filtered_data[filtered_data["Authority"].eq(selected_authority)]
if selected_authority == "All":
    map_center = [54.0, -2.0]
    map_zoom = 5
else:
    authority_boundary = lad_boundaries[
        lad_boundaries["LAD24NM"].eq(selected_authority)
    ]

    if authority_boundary.empty:
        map_center = [54.0, -2.0]
        map_zoom = 5
    else:
        authority_geometry = authority_boundary.union_all()
        min_lon, min_lat, max_lon, max_lat = authority_geometry.bounds
        map_center = [(min_lat + max_lat) / 2, (min_lon + max_lon) / 2]
        map_zoom = 8

filtered_wards = wards.copy()

if selected_year != "All":
    filtered_wards = filtered_wards[
        filtered_wards["collision_year"].astype(str) == selected_year
    ]

fatal_data = filtered_data.copy()
area_counts = (
    filtered_data["urban_or_rural_area"]
    .map({1: "Urban", 2: "Rural"})
    .value_counts()
    .rename_axis("Area")
    .reset_index(name="Collisions")
)


authority_counts = (
    filtered_data["local_authority_ons_district"]
    .astype("string")
    .value_counts()
    .rename_axis("LAD24CD")
    .reset_index(name="Collisions")
)

top_authorites = (
    authority_counts.merge(lad_names, on="LAD24CD", how="inner")
    .assign(Authority=lambda x: x["LAD24NM"])
    .sort_values("Collisions", ascending=False)
    .head(10)
)

top_authorites["Share"] = (
    top_authorites["Collisions"] / top_authorites["Collisions"].sum()
)
top_wards = (
    filtered_wards.groupby(["ward_authority_name", "ward_name"])
    .size()
    .rename("Collisions")
    .reset_index()
    .sort_values("Collisions", ascending=False)
    .head(10)
)


severity_counts = (
    filtered_data.groupby(["Area", "Severity"]).size().reset_index(name="Collisions")
)

severity_counts = severity_counts.sort_values(["Area", "Severity"])

total = area_counts["Collisions"].sum()

locations = (
    filtered_data[
        filtered_data["latitude"].between(49.8, 60.9)
        & filtered_data["longitude"].between(-8.7, 2.1)
    ]
    .groupby(["latitude", "longitude"], as_index=False)
    .size()
)
heat_points = [
    [row.latitude, row.longitude, row.size] for row in locations.itertuples(index=False)
]

collision_map = folium.Map(location=map_center, zoom_start=map_zoom, tiles=None)
folium.TileLayer(
    tiles=tile_url,
    attr='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> '
    '&copy; <a href="https://carto.com/">CARTO</a>',
    name="CartoDB Positron",
).add_to(collision_map)


HeatMap(
    heat_points,
    radius=18,
    blur=14,
    min_opacity=0.25,
    max_zoom=13,
    gradient={
        0.2: "#d7f7e8",
        0.45: "#55c493",
        0.65: "#087A67",
        1.0: "#00483f",
    },
).add_to(collision_map)

lad_boundaries["Authority"] = lad_boundaries["LAD24NM"].astype("string").str.strip()

top_ward_by_authority = {}
ward_hover_frame = filtered_wards.dropna(
    subset=["ward_authority_name", "ward_name"]
).copy()
if not ward_hover_frame.empty:
    ward_hover_counts = (
        ward_hover_frame.groupby(["ward_authority_name", "ward_name"])
        .size()
        .rename("Collisions")
        .reset_index()
    )
    for authority, authority_wards in ward_hover_counts.groupby(
        "ward_authority_name"
    ):
        top_ward_by_authority[str(authority).strip()] = str(
            authority_wards.sort_values("Collisions", ascending=False)
            .iloc[0]["ward_name"]
        )

hover_boundaries = lad_boundaries[
    ["LAD24CD", "LAD24NM", "geometry"]
].copy()
hover_boundaries["Authority"] = hover_boundaries["LAD24NM"].astype(str).str.strip()
hover_boundaries["Top ward"] = hover_boundaries["Authority"].map(
    lambda authority: top_ward_by_authority.get(authority, "—")
)

folium.GeoJson(
    hover_boundaries,
    name="Authority hover",
    style_function=lambda feature: {
        "fill": False,
        "fillOpacity": 0,
        "color": "#087A67",
        "weight": 0.35,
        "opacity": 0.25,
    },
    highlight_function=lambda feature: {
        "fill": True,
        "fillColor": "#087A67",
        "fillOpacity": 0.12,
        "color": "#087A67",
        "weight": 2,
        "opacity": 0.8,
    },
    tooltip=folium.GeoJsonTooltip(
        fields=["Authority", "Top ward"],
        aliases=["Authority:", "Top ward:"],
        sticky=True,
        labels=True,
        localize=True,
    ),
).add_to(collision_map)

authority_boundary = (
    lad_boundaries[lad_boundaries["Authority"].eq(str(selected_authority).strip())]
    if selected_authority != "All"
    else lad_boundaries.iloc[0:0]
)

if not authority_boundary.empty:
    west, south, east, north = authority_boundary.to_crs("EPSG:4326").total_bounds
    collision_map.fit_bounds(
        [[south, west], [north, east]],
        padding=(20, 20),
        max_zoom=11,
    )

fig = px.pie(
    area_counts,
    names="Area",
    values="Collisions",
    hole=0.5,
    color="Area",
    color_discrete_map={"Urban": COLORS["Urban"], "Rural": COLORS["Rural"]},
)


fig_wards = px.bar(
    top_wards,
    x="Collisions",
    y="ward_name",
    orientation="h",
    custom_data=["ward_authority_name"],
    color_discrete_sequence=["#087A67"],
)

fig_fatal = px.histogram(
    fatal_data,
    x="Year",
    color="Area",
    color_discrete_map={
        "Urban": "#087A67",
        "Rural": "#F1A51C",
    },
)

fig_severity = px.bar(
    severity_counts,
    x="Area",
    y="Collisions",
    color="Severity",
    barmode="stack",
    category_orders={
        "Area": ["Urban", "Rural"],
        "Severity": ["Fatal", "Serious", "Slight"],
    },
    color_discrete_map={
        "Fatal": "#087A67",
        "Serious": "#F06A14",
        "Slight": "#F1A51C",
    },
)

fig_wards.update_layout(
    height=220,
    margin={"l": 90, "r": 12, "t": 8, "b": 35},
    xaxis={"title": None, "rangemode": "tozero"},
    yaxis={"title": None, "categoryorder": "trace"},
)

authority_fig = px.bar(
    top_authorites.sort_values("Collisions", ascending=True),
    x="Collisions",
    y="Authority",
    orientation="h",
    color_discrete_sequence=["#087A67"],
)

authority_fig.update_layout(
    height=220,
    margin={"l": 105, "r": 12, "t": 8, "b": 35},
    xaxis={"title": None, "rangemode": "tozero"},
    yaxis={"title": None},
)

fig.update_layout(
    height=220,
    margin={"l": 25, "r": 25, "t": 12, "b": 12},
    showlegend=True,
    legend={"orientation": "v", "x": 1.0, "y": 0.5},
    annotations=[
        {
            "text": format_number(total),
            "x": 0.5,
            "y": 0.5,
            "showarrow": False,
            "font": {"size": 24},
        }
    ],
)

fig_fatal.update_layout(
    height=220,
    margin={"l": 45, "r": 12, "t": 8, "b": 42},
    bargap=0.15,
    xaxis={"title": None, "dtick": 1},
    yaxis={"title": None, "rangemode": "tozero"},
    legend={"orientation": "h", "y": -0.22},
)

fig_severity.update_layout(
    height=220,
    margin={"l": 45, "r": 12, "t": 8, "b": 42},
    bargap=0.35,
    xaxis={"title": None},
    yaxis={"title": None, "rangemode": "tozero"},
    legend={"orientation": "h", "y": -0.22},
)

dashboard_view = st.segmented_control(
    "Dashboard section",
    ["Overview", "Location", "Authorities & wards", "Trends & severity"],
    default="Overview",
    key="dashboard_view",
    label_visibility="collapsed",
)

if dashboard_view == "Overview":
    urban_count = int(
        filtered_data["Area"].eq("Urban").sum()
    )
    rural_count = int(
        filtered_data["Area"].eq("Rural").sum()
    )
    urban_share = urban_count / len(filtered_data) * 100 if len(filtered_data) else 0
    rural_share = rural_count / len(filtered_data) * 100 if len(filtered_data) else 0

    severe_severities = {"Fatal", "Serious"}
    severe_mask = filtered_data["Severity"].isin(severe_severities)
    urban_rows = filtered_data["Area"].eq("Urban")
    rural_rows = filtered_data["Area"].eq("Rural")
    urban_severe_rate = (
        (severe_mask & urban_rows).sum() / urban_rows.sum() * 100
        if urban_rows.sum()
        else 0
    )
    rural_severe_rate = (
        (severe_mask & rural_rows).sum() / rural_rows.sum() * 100
        if rural_rows.sum()
        else 0
    )
    rural_severe_gap = rural_severe_rate - urban_severe_rate

    top_authority = (
        top_authorites.iloc[0]
        if not top_authorites.empty
        else None
    )
    authority_share = (
        top_authority["Collisions"] / top_authorites["Collisions"].sum() * 100
        if top_authority is not None and top_authorites["Collisions"].sum()
        else 0
    )

    ward_frame = filtered_wards.copy()
    if selected_authority != "All":
        ward_frame = ward_frame[
            ward_frame["ward_authority_name"].eq(selected_authority)
        ]
    ward_totals = (
        ward_frame.groupby(["ward_authority_name", "ward_name"])
        .size()
        .rename("Collisions")
        .reset_index()
    )
    top_ward = (
        ward_totals.sort_values("Collisions", ascending=False).iloc[0]
        if not ward_totals.empty
        else None
    )
    ward_share = (
        top_ward["Collisions"] / ward_totals["Collisions"].sum() * 100
        if top_ward is not None and ward_totals["Collisions"].sum()
        else 0
    )

    overview_metrics = st.columns(3, gap="medium")
    overview_metrics[0].metric(
        "Urban share of collisions",
        f"{urban_share:.1f}%",
        border=True,
    )
    overview_metrics[1].metric(
        "Rural severe collisions",
        f"{rural_severe_rate:.1f}%",
        border=True,
    )
    overview_metrics[2].metric(
        "Rural severe vs urban",
        f"{rural_severe_gap:+.1f} pts",
        border=True,
    )

    overview_highlights = st.columns(2, gap="medium")
    overview_highlights[0].metric(
        "Top local authority",
        top_authority["Authority"] if top_authority is not None else "—",
        f"{authority_share:.1f}% of selected collisions",
        border=True,
    )
    overview_highlights[1].metric(
        "Top ward",
        top_ward["ward_name"] if top_ward is not None else "—",
        f"{ward_share:.1f}% of ward collisions",
        border=True,
    )

    overview_left, overview_right = st.columns(2, gap="large")
    with overview_left:
        with st.container(border=True):
            st.markdown("**Collision location density**")
            st.caption("Heatmap showing collision location density")
            st_folium(
                collision_map,
                height=420,
                use_container_width=True,
                returned_objects=[],
                key=f"overview_map_{selected_authority}_{selected_area}",
            )
    with overview_right:
        with st.container(border=True):
            st.markdown("**Collisions by area type**")
            st.caption("Urban and rural collision counts")
            st.plotly_chart(fig, width="stretch")

elif dashboard_view == "Location":
    with st.container(border=True):
        st.markdown("**Collision location density**")
        st.caption("Heatmap showing collision location density")
        st_folium(
            collision_map,
            height=620,
            use_container_width=True,
            returned_objects=[],
            key=f"location_map_{selected_authority}_{selected_area}",
        )

elif dashboard_view == "Authorities & wards":
    authority_column, ward_column = st.columns(2, gap="large")
    with authority_column:
        with st.container(border=True):
            st.markdown("**Top 10 authorities by collisions**")
            st.caption("Ranked by total collision count")
            st.plotly_chart(authority_fig, width="stretch")
    with ward_column:
        with st.container(border=True):
            st.markdown("**Top 10 wards by collisions**")
            st.caption("Ranked by total collision count")
            st.plotly_chart(fig_wards, width="stretch")

else:
    fatal_column, severity_column = st.columns(2, gap="large")
    with fatal_column:
        with st.container(border=True):
            st.markdown("**Fatal collisions by year**")
            st.caption("Annual fatal totals split by area type")
            st.plotly_chart(fig_fatal, width="stretch")
    with severity_column:
        with st.container(border=True):
            st.markdown("**Collisions by area type and severity**")
            st.caption("Urban and rural counts split by severity")
            st.plotly_chart(fig_severity, width="stretch")
