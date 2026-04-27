from __future__ import annotations

import json
import time
from pathlib import Path

import requests

from src.models import OsmWay, TrackPoint
from src.config import (
    BBOX_BUFFER_DEGREES,
    DEBUG,
    OVERPASS_MIRRORS,
    OVERPASS_TIMEOUT_S,
    USER_AGENT,
)

# debug/ se crea junto al script cuando hay errores o en modo debug
_DEBUG_DIR = Path(__file__).resolve().parents[2] / "debug"

# Timeouts separados: (conectar, leer).
# Conectar: si no responde en 15s, el servidor no está disponible.
# Leer: la query puede tardar hasta 120s en procesarse en el servidor.
_CONNECT_TIMEOUT_S = 15
_READ_TIMEOUT_S = 120


class OverpassClient:
    """
    Fetches all highway ways inside the route bounding box.
    Tries each mirror in order; on failure saves a debug file and moves on.
    """

    def fetch_ways(self, points: list[TrackPoint]) -> list[OsmWay]:
        bbox = self._compute_bbox(points)
        query = self._build_query(bbox)

        if DEBUG:
            _DEBUG_DIR.mkdir(exist_ok=True)
            _save_debug("query.txt", query)
            print("  [debug] query guardada en debug/query.txt")

        errors: list[str] = []

        for i, mirror in enumerate(OVERPASS_MIRRORS, 1):
            host = mirror.split("/")[2]
            print(f"  Intentando {host}...", end=" ", flush=True)
            try:
                ways = self._request(mirror, query, attempt=i)
                print("OK")
                return ways
            except RuntimeError as exc:
                print(f"ERROR — {exc}")
                errors.append(f"{host}: {exc}")

        if DEBUG:
            _save_debug("errors.txt", "\n".join(errors))
        raise RuntimeError(
            "Ningún servidor de OpenStreetMap respondió.\n"
            "  Revisa debug/errors.txt y debug/query.txt para diagnosticar.\n"
            "  Errores:\n" + "\n".join(f"    • {e}" for e in errors)
        )

    def _request(self, url: str, query: str, attempt: int) -> list[OsmWay]:
        timeout = (_CONNECT_TIMEOUT_S, _READ_TIMEOUT_S)
        try:
            t0 = time.monotonic()
            response = requests.post(
                url,
                data={"data": query},
                timeout=timeout,
                headers={"User-Agent": USER_AGENT},
            )
            elapsed = time.monotonic() - t0
            if DEBUG:
                _save_debug(
                    f"response_{attempt}_status.txt",
                    f"URL: {url}\nHTTP {response.status_code} en {elapsed:.1f}s\n\n"
                    + response.text[:4000],
                )
            response.raise_for_status()
        except requests.exceptions.ConnectTimeout:
            raise RuntimeError(f"no se pudo conectar en {_CONNECT_TIMEOUT_S}s")
        except requests.exceptions.ReadTimeout:
            raise RuntimeError(f"el servidor no respondió en {_READ_TIMEOUT_S}s")
        except requests.exceptions.ConnectionError as exc:
            raise RuntimeError(f"error de red: {exc}") from exc
        except requests.exceptions.HTTPError as exc:
            raise RuntimeError(f"HTTP {response.status_code}") from exc
        except requests.RequestException as exc:
            raise RuntimeError(str(exc)) from exc

        try:
            data = response.json()
        except json.JSONDecodeError as exc:
            if DEBUG:
                _save_debug(f"response_{attempt}_raw.txt", response.text[:8000])
                raise RuntimeError(f"respuesta no es JSON válido — ver debug/response_{attempt}_raw.txt") from exc
            raise RuntimeError("respuesta no es JSON válido") from exc

        return self._parse_response(data)

    def _compute_bbox(
        self, points: list[TrackPoint]
    ) -> tuple[float, float, float, float]:
        lats = [p.lat for p in points]
        lons = [p.lon for p in points]
        buf = BBOX_BUFFER_DEGREES
        return (
            min(lats) - buf,
            min(lons) - buf,
            max(lats) + buf,
            max(lons) + buf,
        )

    def _build_query(self, bbox: tuple[float, float, float, float]) -> str:
        s, w, n, e = bbox
        return (
            f"[out:json][timeout:{OVERPASS_TIMEOUT_S}];"
            f'way["highway"]({s:.6f},{w:.6f},{n:.6f},{e:.6f});'
            f"out geom;"
        )

    def _parse_response(self, data: dict) -> list[OsmWay]:
        ways: list[OsmWay] = []

        for element in data.get("elements", []):
            if element.get("type") != "way":
                continue
            highway = element.get("tags", {}).get("highway", "")
            if not highway:
                continue
            geometry = element.get("geometry", [])
            if len(geometry) < 2:
                continue

            nodes = tuple((float(n["lat"]), float(n["lon"])) for n in geometry)
            ways.append(OsmWay(osm_id=element["id"], highway=highway, nodes=nodes))

        return ways


def _save_debug(filename: str, content: str) -> None:
    try:
        (_DEBUG_DIR / filename).write_text(content, encoding="utf-8")
    except OSError:
        pass
