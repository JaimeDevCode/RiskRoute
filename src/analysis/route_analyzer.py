from __future__ import annotations

from src.gpx.geometry import haversine_m
from src.models import AnalysisResult, TrackPoint
from src.road_type import RoadType


class RouteAnalyzer:
    """Accumulates per-type distances and produces an AnalysisResult."""

    def analyze(
        self,
        points: list[TrackPoint],
        classifications: list[RoadType],
        gpx_filename: str,
    ) -> AnalysisResult:
        road_m = path_m = unknown_m = 0.0

        for i in range(len(points) - 1):
            segment_m = haversine_m(
                points[i].lat, points[i].lon,
                points[i + 1].lat, points[i + 1].lon,
            )
            road_type = classifications[i]
            if road_type is RoadType.ROAD:
                road_m += segment_m
            elif road_type is RoadType.PATH:
                path_m += segment_m
            else:
                unknown_m += segment_m

        total_m = road_m + path_m + unknown_m

        return AnalysisResult(
            gpx_filename=gpx_filename,
            total_km=total_m / 1000.0,
            road_km=road_m / 1000.0,
            path_km=path_m / 1000.0,
            unknown_km=unknown_m / 1000.0,
        )
