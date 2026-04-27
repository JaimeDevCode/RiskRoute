from __future__ import annotations

import math

from src.classification.base import RoadClassifier
from src.config import SEARCH_RADIUS_M
from src.gpx.geometry import point_to_segment_distance_m
from src.models import OsmWay, TrackPoint
from src.road_type import RoadType, classify_highway_tag


class OsmRoadClassifier(RoadClassifier):
    """
    Classifies each track point by finding the nearest OSM way within
    *search_radius_m* metres.  A bounding-box pre-filter avoids checking
    every way against every point, keeping the inner loop small.
    """

    def __init__(self, search_radius_m: float = SEARCH_RADIUS_M) -> None:
        self._radius = search_radius_m

    def classify(self, points: list[TrackPoint], ways: list[OsmWay]) -> list[RoadType]:
        return [self._classify_point(p, ways) for p in points]

    def _classify_point(self, point: TrackPoint, ways: list[OsmWay]) -> RoadType:
        candidates = self._candidates_near(point, ways)

        best_dist = float("inf")
        best_highway = ""

        for way in candidates:
            dist = self._min_dist_to_way(point, way)
            if dist < best_dist:
                best_dist = dist
                best_highway = way.highway

        if best_dist <= self._radius:
            return classify_highway_tag(best_highway)
        return RoadType.UNKNOWN

    def _candidates_near(self, point: TrackPoint, ways: list[OsmWay]) -> list[OsmWay]:
        lat_margin = self._radius / 111_320.0
        lon_margin = self._radius / (111_320.0 * math.cos(math.radians(point.lat)))
        return [
            w for w in ways
            if (
                w.min_lat - lat_margin <= point.lat <= w.max_lat + lat_margin
                and w.min_lon - lon_margin <= point.lon <= w.max_lon + lon_margin
            )
        ]

    def _min_dist_to_way(self, point: TrackPoint, way: OsmWay) -> float:
        min_dist = float("inf")
        nodes = way.nodes
        for i in range(len(nodes) - 1):
            a_lat, a_lon = nodes[i]
            b_lat, b_lon = nodes[i + 1]
            dist = point_to_segment_distance_m(
                point.lat, point.lon,
                a_lat, a_lon,
                b_lat, b_lon,
            )
            if dist < min_dist:
                min_dist = dist
        return min_dist
