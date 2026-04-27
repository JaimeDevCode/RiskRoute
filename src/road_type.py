from enum import Enum, auto


class RoadType(Enum):
    ROAD = auto()
    PATH = auto()
    UNKNOWN = auto()


_ROAD_TAGS: frozenset[str] = frozenset({
    "motorway", "motorway_link",
    "trunk", "trunk_link",
    "primary", "primary_link",
    "secondary", "secondary_link",
    "tertiary", "tertiary_link",
    "residential", "living_street",
    "service", "road", "unclassified",
})

_PATH_TAGS: frozenset[str] = frozenset({
    "track", "path", "footway",
    "bridleway", "cycleway", "pedestrian", "steps",
})


def classify_highway_tag(highway: str) -> RoadType:
    if highway in _ROAD_TAGS:
        return RoadType.ROAD
    if highway in _PATH_TAGS:
        return RoadType.PATH
    return RoadType.UNKNOWN
