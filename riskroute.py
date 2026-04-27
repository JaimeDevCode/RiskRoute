#!/usr/bin/env python3
"""
RiskRoute — Analiza el tipo de vía de una ruta GPX.

Uso:
    python riskroute.py "ruta.gpx"   # argumento directo
    python riskroute.py              # abre el explorador de archivos
"""
from __future__ import annotations

import os
import sys
import xml.etree.ElementTree as ET

# Ensure the terminal uses UTF-8 so box-drawing and block characters render
# correctly on Windows (cmd.exe / PowerShell default to cp1252).
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def _abort(message: str, code: int = 1) -> None:
    print(f"\n  Error: {message}\n")
    sys.exit(code)


def main() -> None:
    from src.input.factory import FileInputFactory
    from src.gpx.parser import GpxParser
    from src.gpx.sampler import PointSampler
    from src.api.overpass import OverpassClient
    from src.classification.osm_classifier import OsmRoadClassifier
    from src.classification.hybrid_classifier import HybridClassifier
    from src.analysis.route_analyzer import RouteAnalyzer
    from src.rendering.renderer import ReportRenderer
    from src.config import GOOGLE_API_KEY

    # ── 1. Obtener ruta del archivo ──────────────────────────────────────────
    provider = FileInputFactory.create()
    try:
        gpx_path = provider.get_path()
    except ValueError as exc:
        _abort(str(exc))

    if not gpx_path:
        print("\n  No se seleccionó ningún archivo. Saliendo.\n")
        sys.exit(0)

    if not os.path.isfile(gpx_path):
        _abort(f"Archivo no encontrado: {gpx_path}")

    # ── 2. Parsear GPX ───────────────────────────────────────────────────────
    print(f"\n  Leyendo {os.path.basename(gpx_path)}...")
    try:
        points = GpxParser().parse(gpx_path)
    except (ValueError, ET.ParseError) as exc:
        _abort(str(exc))

    if not points:
        _abort("El archivo GPX no contiene puntos de ruta (<trkpt>).")

    print(f"  {len(points):,} puntos encontrados.")

    # ── 3. Muestrear ─────────────────────────────────────────────────────────
    sampled = PointSampler().sample(points)
    print(f"  {len(sampled):,} puntos representativos tras el muestreo (cada ~50 m).")

    # ── 4. Consultar OpenStreetMap ───────────────────────────────────────────
    print("  Consultando OpenStreetMap (1 petición)...")
    try:
        ways = OverpassClient().fetch_ways(sampled)
    except RuntimeError as exc:
        _abort(str(exc))

    print(f"  {len(ways):,} vías OSM obtenidas.")

    # ── 5. Clasificar ────────────────────────────────────────────────────────
    google_client = None
    if GOOGLE_API_KEY:
        from src.api.google_roads import GoogleRoadsClient
        google_client = GoogleRoadsClient(GOOGLE_API_KEY)
        print("  Google Roads API habilitada — los tramos desconocidos serán re-consultados.")

    print("  Clasificando tramos con OSM...")
    classifier = HybridClassifier(OsmRoadClassifier(), google_client)
    classifications = classifier.classify(sampled, ways)

    # ── 6. Analizar ──────────────────────────────────────────────────────────
    result = RouteAnalyzer().analyze(sampled, classifications, gpx_path)

    # ── 7. Mostrar resultado ─────────────────────────────────────────────────
    ReportRenderer().render(result)


if __name__ == "__main__":
    main()
