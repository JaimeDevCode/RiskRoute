from __future__ import annotations

import requests

from src.models import TrackPoint
from src.config import USER_AGENT

_SNAP_URL = "https://roads.googleapis.com/v1/snapToRoads"
_CHUNK_SIZE = 100
_TIMEOUT_S = 30


class GoogleRoadsClient:
    """
    Thin wrapper around the Google Roads Snap to Roads API.
    Used only to determine which track points lie on a road known to Google.
    """

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def snap_to_roads(self, points: list[TrackPoint]) -> set[int]:
        """
        Return the set of indices (within *points*) that snapped to a road.
        Points absent from the result have no road within snap distance.
        Processes chunks of up to 100 points per API request.
        """
        snapped: set[int] = set()
        for offset in range(0, len(points), _CHUNK_SIZE):
            chunk = points[offset : offset + _CHUNK_SIZE]
            for local_idx in self._snap_chunk(chunk):
                snapped.add(local_idx + offset)
        return snapped

    def _snap_chunk(self, points: list[TrackPoint]) -> set[int]:
        path = "|".join(f"{p.lat},{p.lon}" for p in points)
        try:
            response = requests.get(
                _SNAP_URL,
                params={"path": path, "key": self._api_key, "interpolate": "false"},
                timeout=_TIMEOUT_S,
                headers={"User-Agent": USER_AGENT},
            )
            response.raise_for_status()
        except requests.exceptions.Timeout:
            raise RuntimeError("timeout al contactar Google Roads API")
        except requests.exceptions.HTTPError as exc:
            raise RuntimeError(f"HTTP {response.status_code} de Google Roads API") from exc
        except requests.RequestException as exc:
            raise RuntimeError(f"error de red con Google Roads API: {exc}") from exc

        data = response.json()

        if "error" in data:
            msg = data["error"].get("message", "error desconocido")
            code = data["error"].get("code", "?")
            raise RuntimeError(f"Google Roads API [{code}]: {msg}")

        return {
            pt["originalIndex"]
            for pt in data.get("snappedPoints", [])
            if "originalIndex" in pt
        }
