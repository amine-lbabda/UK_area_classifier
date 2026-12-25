from pathlib import Path

MAIN_PATH = Path(__file__).resolve().parent.parent / "data"
BOUNDARY_FILE = MAIN_PATH / "police_force_areas_2024.geojson"
LAD_FILE = MAIN_PATH / "LAD_MAY_(2024)_EW_BUC_to_Rural_Urban_Classification.geojson"
AUTHORITY_CATEGORIES_MAP = MAIN_PATH / "authority_category_mappings.json"
PATH_DATA = MAIN_PATH / "df_clean_test.csv"
WARD_DATA = MAIN_PATH / "collision_ward_mapping_2021_2025.csv"

FORM_FIELDS_BY_STEP = (
    ("date_collision", "collision_severity", "collision_injury_based"),
    (
        "road_type",
        "light_condition",
        "weather_condition",
        "road_surface_condition",
        "police_attended",
    ),
    (
        "number_of_vehicles",
        "number_of_casualties",
        "first_road_class",
        "first_road_number",
        "second_road_class",
        "second_road_number",
        "speed_limit",
    ),
)
FORM_STEP_LABELS = ("Collision", "Conditions", "Vehicles & roads", "Location")

COLORS = {
    "Urban": "#087A67",
    "Rural": "#F1A51C",
}
