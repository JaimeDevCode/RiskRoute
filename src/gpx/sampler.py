from __future__ import annotations

from src.models import TrackPoint
from src.gpx.geometry import haversine_m
from src.config import SAMPLE_DISTANCE_M


class PointSampler:
    """Down-samples a track to one representative point every N metres."""

    def __init__(self, sample_distance_m: float = SAMPLE_DISTANCE_M) -> None:
        self._step = sample_distance_m

    def sample(self, points: list[TrackPoint]) -> list[TrackPoint]:
        if len(points) <= 1:
            return list(points)

        sampled: list[TrackPoint] = [points[0]]
        accumulated = 0.0

        for prev, curr in zip(points, points[1:]):
            accumulated += haversine_m(prev.lat, prev.lon, curr.lat, curr.lon)
            if accumulated >= self._step:
                sampled.append(curr)
                accumulated = 0.0

        if sampled[-1] is not points[-1]:
            sampled.append(points[-1])

        return sampled
