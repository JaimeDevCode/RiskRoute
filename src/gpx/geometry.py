from __future__ import annotations

import math


_EARTH_RADIUS_M = 6_371_000.0
_LAT_SCALE = 111_320.0


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in metres between two geographic coordinates."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lam = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lam / 2) ** 2
    return _EARTH_RADIUS_M * 2 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def point_to_segment_distance_m(
    p_lat: float,
    p_lon: float,
    a_lat: float,
    a_lon: float,
    b_lat: float,
    b_lon: float,
) -> float:
    """
    Approximate perpendicular distance in metres from point P to segment AB.
    Uses local tangent-plane projection — accurate for distances under ~1 km.
    """
    lat_mid = (a_lat + b_lat) / 2.0
    lon_scale = _LAT_SCALE * math.cos(math.radians(lat_mid))

    px = (p_lon - a_lon) * lon_scale
    py = (p_lat - a_lat) * _LAT_SCALE
    bx = (b_lon - a_lon) * lon_scale
    by = (b_lat - a_lat) * _LAT_SCALE

    seg_len_sq = bx * bx + by * by
    if seg_len_sq == 0.0:
        return math.sqrt(px * px + py * py)

    t = max(0.0, min(1.0, (px * bx + py * by) / seg_len_sq))
    dx = px - t * bx
    dy = py - t * by
    return math.sqrt(dx * dx + dy * dy)
