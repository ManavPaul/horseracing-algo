"""
Known track codes, locations, and metadata.
Used for weather lookup and track-specific adjustments.
"""

TRACKS = {
    "MTH": {"name": "Monmouth Park",         "city": "Oceanport",     "state": "NJ", "lat": 40.3151, "lon": -74.0175, "tz": "America/New_York"},
    "BEL": {"name": "Belmont Park",           "city": "Elmont",        "state": "NY", "lat": 40.7126, "lon": -73.7268, "tz": "America/New_York"},
    "AQU": {"name": "Aqueduct",               "city": "Jamaica",       "state": "NY", "lat": 40.6695, "lon": -73.8355, "tz": "America/New_York"},
    "SAR": {"name": "Saratoga",               "city": "Saratoga Spgs", "state": "NY", "lat": 43.0731, "lon": -73.7738, "tz": "America/New_York"},
    "CD":  {"name": "Churchill Downs",        "city": "Louisville",    "state": "KY", "lat": 38.2027, "lon": -85.7706, "tz": "America/New_York"},
    "KEE": {"name": "Keeneland",              "city": "Lexington",     "state": "KY", "lat": 38.0498, "lon": -84.5990, "tz": "America/New_York"},
    "GP":  {"name": "Gulfstream Park",        "city": "Hallandale",    "state": "FL", "lat": 25.9820, "lon": -80.1512, "tz": "America/New_York"},
    "TAM": {"name": "Tampa Bay Downs",        "city": "Oldsmar",       "state": "FL", "lat": 28.0327, "lon": -82.6638, "tz": "America/New_York"},
    "PRX": {"name": "Parx Racing",            "city": "Bensalem",      "state": "PA", "lat": 40.1107, "lon": -74.9500, "tz": "America/New_York"},
    "LRL": {"name": "Laurel Park",            "city": "Laurel",        "state": "MD", "lat": 39.0885, "lon": -76.8568, "tz": "America/New_York"},
    "PIM": {"name": "Pimlico",                "city": "Baltimore",     "state": "MD", "lat": 39.3376, "lon": -76.6799, "tz": "America/New_York"},
    "DEL": {"name": "Delaware Park",          "city": "Stanton",       "state": "DE", "lat": 39.5546, "lon": -75.6810, "tz": "America/New_York"},
    "SA":  {"name": "Santa Anita Park",       "city": "Arcadia",       "state": "CA", "lat": 34.1438, "lon": -117.9964,"tz": "America/Los_Angeles"},
    "DMR": {"name": "Del Mar",                "city": "Del Mar",       "state": "CA", "lat": 32.9719, "lon": -117.2652,"tz": "America/Los_Angeles"},
    "GG":  {"name": "Golden Gate Fields",     "city": "Albany",        "state": "CA", "lat": 37.8882, "lon": -122.3106,"tz": "America/Los_Angeles"},
    "FG":  {"name": "Fair Grounds",           "city": "New Orleans",   "state": "LA", "lat": 29.9857, "lon": -90.0794, "tz": "America/Chicago"},
    "EVD": {"name": "Evangeline Downs",       "city": "Opelousas",     "state": "LA", "lat": 30.5335, "lon": -92.0818, "tz": "America/Chicago"},
    "OP":  {"name": "Oaklawn Park",           "city": "Hot Springs",   "state": "AR", "lat": 34.5037, "lon": -93.0552, "tz": "America/Chicago"},
    "HAW": {"name": "Hawthorne Race Course",  "city": "Cicero",        "state": "IL", "lat": 41.8453, "lon": -87.7473, "tz": "America/Chicago"},
    "AP":  {"name": "Arlington Park",         "city": "Arlington Hts", "state": "IL", "lat": 42.0725, "lon": -87.9892, "tz": "America/Chicago"},
    "IND": {"name": "Indiana Grand",          "city": "Shelbyville",   "state": "IN", "lat": 39.5356, "lon": -85.8252, "tz": "America/New_York"},
    "TDN": {"name": "Thistledown",            "city": "N. Randall",    "state": "OH", "lat": 41.4375, "lon": -81.5143, "tz": "America/New_York"},
    "BTP": {"name": "Belterra Park",          "city": "Cincinnati",    "state": "OH", "lat": 39.1070, "lon": -84.2782, "tz": "America/New_York"},
    "TUP": {"name": "Turf Paradise",          "city": "Phoenix",       "state": "AZ", "lat": 33.5984, "lon": -112.0964,"tz": "America/Phoenix"},
    "SUN": {"name": "Sunland Park",           "city": "Sunland Park",  "state": "NM", "lat": 31.7957, "lon": -106.5822,"tz": "America/Denver"},
    "RUI": {"name": "Ruidoso Downs",          "city": "Ruidoso Downs", "state": "NM", "lat": 33.3321, "lon": -105.6039,"tz": "America/Denver"},
    "PEN": {"name": "Penn National",          "city": "Grantville",    "state": "PA", "lat": 40.4057, "lon": -76.6649, "tz": "America/New_York"},
    "MNR": {"name": "Mountaineer Park",       "city": "Chester",       "state": "WV", "lat": 40.6173, "lon": -80.5607, "tz": "America/New_York"},
    "CLS": {"name": "Columbus",               "city": "Columbus",      "state": "NE", "lat": 41.4299, "lon": -97.3680, "tz": "America/Chicago"},
    "CNL": {"name": "Colonial Downs",         "city": "New Kent",      "state": "VA", "lat": 37.5126, "lon": -76.9985, "tz": "America/New_York"},
    "PHA": {"name": "Philadelphia Park",      "city": "Bensalem",      "state": "PA", "lat": 40.1107, "lon": -74.9500, "tz": "America/New_York"},
    "WO":  {"name": "Woodbine",               "city": "Toronto",       "state": "ON", "lat": 43.7264, "lon": -79.5513, "tz": "America/Toronto"},
    "FP":  {"name": "Fort Erie",              "city": "Fort Erie",     "state": "ON", "lat": 42.9131, "lon": -79.0168, "tz": "America/Toronto"},
    "TP":  {"name": "Turfway Park",           "city": "Florence",      "state": "KY", "lat": 38.9729, "lon": -84.6452, "tz": "America/New_York"},
    "MED": {"name": "Meadowlands",            "city": "E. Rutherford", "state": "NJ", "lat": 40.8136, "lon": -74.0776, "tz": "America/New_York"},
}


def get_track(code: str) -> dict:
    """Return track metadata by code, or a default."""
    return TRACKS.get(code.upper(), {
        "name": code,
        "city": "Unknown",
        "state": "USA",
        "lat": 40.0,
        "lon": -74.0,
        "tz": "America/New_York",
    })


def all_track_options():
    """Return sorted list for the frontend dropdown."""
    return sorted(
        [{"code": k, "name": f"{v['name']} ({k}) — {v['city']}, {v['state']}"} for k, v in TRACKS.items()],
        key=lambda x: x["name"],
    )
