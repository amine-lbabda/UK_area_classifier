import json
from pathlib import Path

import folium
import geopandas as gpd
import pandas as pd
import streamlit as st
from catboost import CatBoostClassifier, Pool
from categories import *
from lookups import *
from streamlit_folium import st_folium

st.set_page_config(layout="wide")

BOUNDARY_FILE = r"data\\police_force_areas_2024.geojson"
LAD_FILE = r"data\\LAD_MAY_(2024)_EW_BUC_to_Rural_Urban_Classification.geojson"
AUTHORITY_CATEGORIES_MAP = (
    Path(__file__).resolve().parent.parent / "data" / "authority_category_mappings.json"
)
st.title("Prediction UK rural/urban area")


@st.cache_data
def load_police_boundaries(file_path: Path):
    boundaries = gpd.read_file(file_path)
    if boundaries.crs is None:
        raise ValueError("Police boundary file has no CRS defined")
    return boundaries.to_crs("EPSG:4326")


@st.cache_data
def load_local_boundaries(file_path: Path):
    boundaries_local = gpd.read_file(file_path)
    if boundaries_local.crs is None:
        raise ValueError("LAD boundary file has no CRS defined")
    return boundaries_local.to_crs("EPSG:4326")


@st.cache_resource
def load_model():
    model_catboost = CatBoostClassifier()
    model_catboost.load_model("models/model_urban_rural")
    return model_catboost


@st.cache_data
def load_authorities(file_path: Path):
    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


police_boundaries = load_police_boundaries(BOUNDARY_FILE)
local_boundaries = load_local_boundaries(LAD_FILE)
model_classification = load_model()
authority_mappings = load_authorities(AUTHORITY_CATEGORIES_MAP)


name_to_police_code = {name: code for code, name in POLICE_FORCE_MAP.items()}

if "selected_location" not in st.session_state:
    st.session_state.selected_location = None

if "collision_location" not in st.session_state:
    st.session_state["collision_location"] = {"last_clicked": None}

if "prediction_explanation" not in st.session_state:
    st.session_state["prediction_explanation"] = None

if "prediction_error" not in st.session_state:
    st.session_state["prediction_error"] = None

if "collision_form_step" not in st.session_state:
    st.session_state["collision_form_step"] = 0

if "collision_form_values" not in st.session_state:
    st.session_state["collision_form_values"] = {}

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


def save_map_click():
    result = st.session_state.get("collision_location") or {}
    clicked = result.get("last_clicked")
    if clicked:
        st.session_state.selected_location = (clicked["lat"], clicked["lng"])


def save_form_step(next_step: int):
    current_step = st.session_state.collision_form_step
    form_values = st.session_state.collision_form_values
    if current_step < len(FORM_FIELDS_BY_STEP):
        for field in FORM_FIELDS_BY_STEP[current_step]:
            if field in st.session_state:
                form_values[field] = st.session_state[field]
    st.session_state.collision_form_step = next_step


@st.fragment
def location_map():
    map_widget = folium.Map(location=[54.0, -2.0], zoom_start=6)
    location = st.session_state.selected_location
    if location is not None:
        folium.Marker(location).add_to(map_widget)
    st_folium(
        map_widget,
        height=450,
        width=500,
        key="collision_location",
        returned_objects=["last_clicked"],
        on_change=save_map_click,
    )


left_column, right_column = st.columns([1.25, 1], gap="large")

with left_column.container(border=True):
    step = st.session_state.collision_form_step
    st.subheader("Collision details" if step < 3 else "Collision location")
    submit = False

    if step < len(FORM_FIELDS_BY_STEP):
        with st.form(key="form_collision", border=False):
            step_fields = FORM_FIELDS_BY_STEP[step]
            for field in step_fields:
                if field in st.session_state.collision_form_values:
                    st.session_state.setdefault(
                        field, st.session_state.collision_form_values[field]
                    )

            st.caption(f"Step {step + 1} of 4 · {FORM_STEP_LABELS[step]}")

            if step == 0:
                st.caption("When did it happen, and how severe was it?")
                date = st.datetime_input("Date and time", key="date_collision")
                st.selectbox(
                    "Collision severity",
                    options=list(COLLISION_SEVERITY),
                    format_func=lambda code: f"{code}-{COLLISION_SEVERITY[code]}",
                    key="collision_severity",
                )
                st.selectbox(
                    "Injury outcome",
                    options=list(COLLISION_INJURY_BASED),
                    format_func=lambda code: f"{code}-{COLLISION_INJURY_BASED[code]}",
                    key="collision_injury_based",
                )
                st.form_submit_button(
                    "Next",
                    on_click=save_form_step,
                    args=(1,),
                    key="collision_form_next",
                )
            elif step == 1:
                st.caption("Describe the road, weather, and response conditions.")
                st.selectbox(
                    "Road type",
                    options=list(ROAD_TYPE),
                    format_func=lambda code: f"{code}-{ROAD_TYPE[code]}",
                    key="road_type",
                )
                st.selectbox(
                    "Light conditions",
                    options=list(LIGHT_CONDITIONS),
                    format_func=lambda code: f"{code}-{LIGHT_CONDITIONS[code]}",
                    key="light_condition",
                )
                st.selectbox(
                    "Weather conditions",
                    options=list(WEATHER_CONDITIONS),
                    format_func=lambda code: f"{code}-{WEATHER_CONDITIONS[code]}",
                    key="weather_condition",
                )
                st.selectbox(
                    "Road conditions",
                    options=list(ROAD_SURFACE_CONDITIONS),
                    format_func=lambda code: f"{code}-{ROAD_SURFACE_CONDITIONS[code]}",
                    key="road_surface_condition",
                )
                st.selectbox(
                    "Police attended",
                    options=list(POLICE_ATTENDANCE),
                    format_func=lambda code: f"{code}-{POLICE_ATTENDANCE[code]}",
                    key="police_attended",
                )
                previous, next_step = st.columns(2)
                with previous:
                    st.form_submit_button(
                        "Previous",
                        on_click=save_form_step,
                        args=(0,),
                        key="collision_form_previous",
                    )
                with next_step:
                    st.form_submit_button(
                        "Next",
                        on_click=save_form_step,
                        args=(2,),
                        key="collision_form_next",
                    )
            else:
                st.caption("Add the vehicles and road details.")
                st.number_input(
                    "Number of vehicles involved", 1, key="number_of_vehicles"
                )
                st.number_input("Number of casualties", 1, key="number_of_casualties")
                st.selectbox(
                    "First road class",
                    options=list(FIRST_ROAD_CLASS),
                    format_func=lambda code: f"{code}-{FIRST_ROAD_CLASS[code]}",
                    key="first_road_class",
                )
                st.number_input("First road number", 1, key="first_road_number")
                st.selectbox(
                    "Second road class",
                    options=list(SECOND_ROAD_CLASS),
                    format_func=lambda code: f"{code}-{SECOND_ROAD_CLASS[code]}",
                    key="second_road_class",
                )
                st.number_input("Second road number", 1, key="second_road_number")
                st.number_input("Speed limit", 10, key="speed_limit")
                previous, next_step = st.columns(2)
                with previous:
                    st.form_submit_button(
                        "Previous",
                        on_click=save_form_step,
                        args=(1,),
                        key="collision_form_previous",
                    )
                with next_step:
                    st.form_submit_button(
                        "Next",
                        on_click=save_form_step,
                        args=(3,),
                        key="collision_form_next",
                    )
    else:
        st.caption(f"Step 4 of 4 · {FORM_STEP_LABELS[step]}")
        st.caption("Select the collision location on the map.")
        location_map()
        previous, predict = st.columns(2)
        with previous:
            st.button(
                "Previous",
                on_click=save_form_step,
                args=(2,),
                key="collision_location_previous",
            )
        with predict:
            submit = st.button("Predict", key="collision_location_predict")

if submit:
    form_values = st.session_state.collision_form_values
    date = form_values["date_collision"]
    severity_code = form_values["collision_severity"]
    collision_injury_based = form_values["collision_injury_based"]
    road_type = form_values["road_type"]
    light_condition = form_values["light_condition"]
    weather_condition = form_values["weather_condition"]
    road_surface_condition = form_values["road_surface_condition"]
    have_police_attented = form_values["police_attended"]
    number_of_vehicles = form_values["number_of_vehicles"]
    number_of_casualties = form_values["number_of_casualties"]
    first_road_class = form_values["first_road_class"]
    first_road_number = form_values["first_road_number"]
    second_road_class = form_values["second_road_class"]
    second_road_number = form_values["second_road_number"]
    speed_limit = form_values["speed_limit"]

    st.session_state.prediction_error = None
    clicked = (st.session_state.get("collision_location") or {}).get("last_clicked")

    if clicked is None:
        st.session_state.prediction_error = "Select a location on the map first."
    else:
        lat = clicked["lat"]
        lon = clicked["lng"]
        matches_police = lookup_police(lat, lon, police_boundaries)
        matches_local = lookup_locals(lat, lon, local_boundaries)

        if matches_police is None or matches_local is None:
            st.session_state.prediction_error = (
                "Could not identify both the police force and local authority "
                "for the selected point."
            )
        elif not isinstance(matches_police, str):
            st.session_state.prediction_error = (
                "Could not identify one police force for this point."
            )
        else:
            lad_code, lad_name = matches_local
            police_code = name_to_police_code[matches_police]
            local_authority_ons_district = authority_mappings[
                "local_authority_ons_district"
            ].get(lad_code, -1)
            local_authority_highway = authority_mappings["local_authority_highway"].get(
                lad_code, -1
            )
            local_authority_highway_current = authority_mappings[
                "local_authority_highway_current"
            ].get(lad_code, -1)

            input_data = {
                "longitude": float(lon),
                "latitude": float(lat),
                "police_force": police_code,
                "collision_severity": severity_code,
                "number_of_vehicles": number_of_vehicles,
                "number_of_casualties": number_of_casualties,
                "day_of_week": (date.weekday() + 1) % 7 + 1,
                "local_authority_ons_district": local_authority_ons_district,
                "local_authority_highway": local_authority_highway,
                "local_authority_highway_current": local_authority_highway_current,
                "first_road_class": first_road_class,
                "first_road_number": first_road_number,
                "road_type": road_type,
                "speed_limit": speed_limit,
                "second_road_class": second_road_class,
                "light_conditions": light_condition,
                "weather_conditions": weather_condition,
                "road_surface_conditions": road_surface_condition,
                "did_police_officer_attend_scene_of_accident": have_police_attented,
                "collision_injury_based": collision_injury_based,
                "date_month": date.month,
                "date_day": date.day,
                "hour": date.hour,
            }
            input_df = pd.DataFrame([input_data])
            feature_names = model_classification.feature_names_
            input_df = input_df.reindex(columns=feature_names)

            prediction = model_classification.predict(input_df).item()
            pool = Pool(
                input_df, cat_features=model_classification.get_cat_feature_indices()
            )
            shap_values = model_classification.get_feature_importance(
                pool, type="ShapValues"
            )[0]
            local = pd.DataFrame(
                {
                    "feature": feature_names,
                    "input value": input_df.iloc[0].to_list(),
                    "contribution": shap_values[:-1],
                }
            )
            top_contributors = (
                local.assign(magnitude=local["contribution"].abs())
                .nlargest(10, "magnitude")
                .sort_values("contribution")
                .drop(columns="magnitude")
            )

            st.session_state.prediction_explanation = {
                "area": "Urban" if prediction == 1 else "Rural",
                "police_force": matches_police,
                "local_authority": f"{lad_name} ({lad_code})",
                "top_contributors": top_contributors,
            }

with right_column.container(border=True):
    st.subheader("Prediction and explanations")

    if st.session_state.prediction_error:
        st.error(st.session_state.prediction_error)

    explanation = st.session_state.prediction_explanation
    if explanation is None:
        st.info("Submit the collision details to see a prediction and its explanation.")
    else:
        st.success(f"Predicted area: {explanation['area']}")
        st.write(f"Police force: {explanation['police_force']}")
        st.write(f"Local authority: {explanation['local_authority']}")

    feature_names = model_classification.feature_names_
    importance_values = model_classification.get_feature_importance(
        type="FeatureImportance"
    )
    importance = (
        pd.Series(importance_values, index=feature_names, name="importance")
        .nlargest(10)
        .sort_values(ascending=False)
    )

    st.subheader("Global feature importance")
    st.bar_chart(importance, horizontal=True, sort=False)

    if explanation is not None:
        st.subheader("Why this prediction?")
        st.caption(
            "SHAP contributions move the model's raw score; they are not "
            "probability-point changes."
        )
        contributors = explanation["top_contributors"]
        st.bar_chart(
            contributors.set_index("feature")["contribution"],
            sort=True,
        )
        st.dataframe(contributors, hide_index=True)
