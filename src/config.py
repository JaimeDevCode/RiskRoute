DEBUG: bool = False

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
