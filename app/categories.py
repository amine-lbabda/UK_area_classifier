COLLISION_SEVERITY = {
    1: "Fatal",
    2: "Serious",
    3: "Slight",
}

DAY_OF_WEEK = {
    1: "Sunday",
    2: "Monday",
    3: "Tuesday",
    4: "Wednesday",
    5: "Thursday",
    6: "Friday",
    7: "Saturday",
}

FIRST_ROAD_CLASS = {
    1: "Motorway",
    2: "A(M)",
    3: "A road",
    4: "B road",
    5: "C road",
    6: "Unclassified",
}

# Code 0 means no second road at the junction / within 20 metres.
SECOND_ROAD_CLASS = {
    0: "No second road",
    1: "Motorway",
    2: "A(M)",
    3: "A road",
    4: "B road",
    5: "C road",
    6: "Unclassified",
}

ROAD_TYPE = {
    1: "Roundabout",
    2: "One-way street",
    3: "Dual carriageway",
    6: "Single carriageway",
    7: "Slip road",
    9: "Unknown",
}

LIGHT_CONDITIONS = {
    1: "Daylight",
    4: "Darkness — lights lit",
    5: "Darkness — lights unlit",
    6: "Darkness — no lighting",
    7: "Darkness — lighting unknown",
}

WEATHER_CONDITIONS = {
    1: "Fine, no high winds",
    2: "Raining, no high winds",
    3: "Snowing, no high winds",
    4: "Fine, with high winds",
    5: "Raining, with high winds",
    6: "Snowing, with high winds",
    7: "Fog or mist",
    8: "Other",
}

ROAD_SURFACE_CONDITIONS = {
    1: "Dry",
    2: "Wet or damp",
    3: "Snow",
    4: "Frost or ice",
    5: "Flood over 3 cm deep",
    6: "Oil or diesel",
    7: "Mud",
    9: "Unknown",
}

POLICE_ATTENDANCE = {
    1: "Yes",
    2: "No",
}

POLICE_FORCE_MAP = {
    1: "Metropolitan Police",
    3: "Cumbria",
    4: "Lancashire",
    5: "Merseyside",
    6: "Greater Manchester",
    7: "Cheshire",
    10: "Northumbria",
    11: "Durham",
    12: "North Yorkshire",
    13: "West Yorkshire",
    14: "South Yorkshire",
    16: "Humberside",
    17: "Cleveland",
    20: "West Midlands",
    21: "Staffordshire",
    22: "West Mercia",
    23: "Warwickshire",
    30: "Derbyshire",
    31: "Nottinghamshire",
    32: "Lincolnshire",
    33: "Leicestershire",
    34: "Northamptonshire",
    35: "Cambridgeshire",
    36: "Norfolk",
    37: "Suffolk",
    40: "Bedfordshire",
    41: "Hertfordshire",
    42: "Essex",
    43: "Thames Valley",
    44: "Hampshire",
    45: "Surrey",
    46: "Kent",
    47: "Sussex",
    48: "City of London",
    50: "Devon and Cornwall",
    52: "Avon and Somerset",
    53: "Gloucestershire",
    54: "Wiltshire",
    55: "Dorset",
    60: "North Wales",
    61: "Gwent",
    62: "South Wales",
    63: "Dyfed-Powys",
    99: "Police Scotland",
}

COLLISION_INJURY_BASED = {
    0: "Based on severity reporting",
    1: "Based on Injury code reporting",
}
