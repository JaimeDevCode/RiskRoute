from __future__ import annotations

from src.api.google_roads import GoogleRoadsClient
from src.classification.base import RoadClassifier
from src.models import OsmWay, TrackPoint
from src.road_type import RoadType


class HybridClassifier(RoadClassifier):
    """
    Two-pass classifier:
      1. OSM Overpass (primary) — classifies all points as ROAD / PATH / UNKNOWN.
      2. Google Roads API (optional) — takes any point still UNKNOWN after OSM
         and checks whether Google can snap it to a road. If it can, the point
         is reclassified as ROAD.

    If no GoogleRoadsClient is provided the result is identical to using the
    OSM classifier alone.
    """

    def __init__(
        self,
        osm_classifier: RoadClassifier,
        google_client: GoogleRoadsClient | None = None,
    ) -> None:
        self._osm = osm_classifier
        self._google = google_client

    def classify(self, points: list[TrackPoint], ways: list[OsmWay]) -> list[RoadType]:
        types = self._osm.classify(points, ways)

        if self._google is None:
            return types

        return self._reclassify_unknown(points, types)

    def _reclassify_unknown(
        self,
        points: list[TrackPoint],
        types: list[RoadType],
    ) -> list[RoadType]:
        unknown_indices = [i for i, t in enumerate(types) if t is RoadType.UNKNOWN]

        if not unknown_indices:
            return types

        unknown_points = [points[i] for i in unknown_indices]
        n_requests = -(-len(unknown_points) // 100)  # ceiling division
        print(
            f"  Google Roads API: consultando {len(unknown_points)} tramos desconocidos "
            f"({n_requests} petición{'es' if n_requests > 1 else ''})..."
        )

        try:
            snapped_local = self._google.snap_to_roads(unknown_points)
        except RuntimeError as exc:
            print(f"  [Google Roads: {exc} — manteniendo clasificación OSM]")
            return types

        result = list(types)
        for local_idx in snapped_local:
            result[unknown_indices[local_idx]] = RoadType.ROAD

        reclassified = len(snapped_local)
        remaining = len(unknown_indices) - reclassified
        print(
            f"  Google Roads API: {reclassified} tramo(s) reclasificado(s) como Carretera, "
            f"{remaining} siguen como Desconocido."
        )
        return result
