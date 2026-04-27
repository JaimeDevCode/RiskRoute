from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class TrackPoint:
    lat: float
    lon: float
    elevation: Optional[float] = None
    timestamp: Optional[str] = None


@dataclass(frozen=True)
class OsmWay:
    osm_id: int
    highway: str
    nodes: tuple[tuple[float, float], ...]
    min_lat: float = field(default=0.0, init=False, repr=False)
    max_lat: float = field(default=0.0, init=False, repr=False)
    min_lon: float = field(default=0.0, init=False, repr=False)
    max_lon: float = field(default=0.0, init=False, repr=False)

    def __post_init__(self) -> None:
        lats = [n[0] for n in self.nodes]
        lons = [n[1] for n in self.nodes]
        object.__setattr__(self, "min_lat", min(lats))
        object.__setattr__(self, "max_lat", max(lats))
        object.__setattr__(self, "min_lon", min(lons))
        object.__setattr__(self, "max_lon", max(lons))


@dataclass
class AnalysisResult:
    gpx_filename: str
    total_km: float
    road_km: float
    path_km: float
    unknown_km: float

    @property
    def road_pct(self) -> float:
        return (self.road_km / self.total_km * 100) if self.total_km > 0 else 0.0

    @property
    def path_pct(self) -> float:
        return (self.path_km / self.total_km * 100) if self.total_km > 0 else 0.0

    @property
    def unknown_pct(self) -> float:
        return (self.unknown_km / self.total_km * 100) if self.total_km > 0 else 0.0
