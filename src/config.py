DEBUG: bool = False

SAMPLE_DISTANCE_M: float = 50.0
SEARCH_RADIUS_M: float = 25.0
BBOX_BUFFER_DEGREES: float = 0.005

OVERPASS_MIRRORS: list[str] = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.openstreetmap.ru/api/interpreter",
]
OVERPASS_TIMEOUT_S: int = 60
USER_AGENT: str = "RiskRoute/1.0"
