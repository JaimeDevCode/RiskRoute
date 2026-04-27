from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Optional

from src.models import TrackPoint


_NS_RE = re.compile(r"^\{([^}]*)\}")


def _namespace(tag: str) -> str:
    m = _NS_RE.match(tag)
    return f"{{{m.group(1)}}}" if m else ""


class GpxParser:
    """Parses a GPX file (1.0 or 1.1) using only the standard library."""

    def parse(self, filepath: str) -> list[TrackPoint]:
        try:
            tree = ET.parse(filepath)
        except ET.ParseError as exc:
            raise ValueError(f"El archivo no es un XML/GPX válido: {exc}") from exc

        root = tree.getroot()
        ns = _namespace(root.tag)
        points: list[TrackPoint] = []

        for trkpt in root.iter(f"{ns}trkpt"):
            point = self._parse_trkpt(trkpt, ns)
            if point is not None:
                points.append(point)

        return points

    def _parse_trkpt(self, trkpt: ET.Element, ns: str) -> Optional[TrackPoint]:
        try:
            lat = float(trkpt.attrib["lat"])
            lon = float(trkpt.attrib["lon"])
        except (KeyError, ValueError):
            return None

        ele_el = trkpt.find(f"{ns}ele")
        elevation = _parse_float(ele_el.text) if ele_el is not None else None

        time_el = trkpt.find(f"{ns}time")
        timestamp = time_el.text.strip() if time_el is not None and time_el.text else None

        return TrackPoint(lat=lat, lon=lon, elevation=elevation, timestamp=timestamp)


def _parse_float(text: Optional[str]) -> Optional[float]:
    if text is None:
        return None
    try:
        return float(text.strip())
    except ValueError:
        return None
