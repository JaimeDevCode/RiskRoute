from abc import ABC, abstractmethod

from src.models import OsmWay, TrackPoint
from src.road_type import RoadType


class RoadClassifier(ABC):
    @abstractmethod
    def classify(self, points: list[TrackPoint], ways: list[OsmWay]) -> list[RoadType]:
        """Return one RoadType per point in the same order as *points*."""
