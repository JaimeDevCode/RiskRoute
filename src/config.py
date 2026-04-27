DEBUG: bool = False

# Optional Google Roads API key.
# Leave empty ("") to use OSM only (default, free).
# When set, UNKNOWN segments are re-queried against Google Roads API:
# those that snap to a road are reclassified as ROAD.
# Get a key at: https://console.cloud.google.com/  (Roads API must be enabled)
GOOGLE_API_KEY: str = ""

SAMPLE_DISTANCE_M: float = 50.0
SEARCH_RADIUS_M: float = 25.0
BBOX_BUFFER_DEGREES: float = 0.005

OVERPASS_MIRRORS: list[str] = [
    "https://overpass-api.de/api/interpreter",           # FOSSGIS — primary
    "https://overpass.kumi.systems/api/interpreter",     # Private.coffee (kumi)
    "https://overpass.private.coffee/api/interpreter",   # Private.coffee
    "https://overpass.openstreetmap.ru/api/interpreter", # openstreetmap.ru
]
OVERPASS_TIMEOUT_S: int = 60
USER_AGENT: str = "RiskRoute/1.0"
