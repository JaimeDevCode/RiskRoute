<div align="center">

# 🗺️ RiskRoute

**Analyze the surface type of any GPX route — free, offline processing, zero API keys.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey?style=for-the-badge)](https://github.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Free](https://img.shields.io/badge/API%20Cost-Free-brightgreen?style=for-the-badge)](https://www.openstreetmap.org/)
[![OpenStreetMap](https://img.shields.io/badge/Powered%20by-OpenStreetMap-7EBC6F?style=for-the-badge&logo=openstreetmap&logoColor=white)](https://www.openstreetmap.org/)

</div>

---

## What is RiskRoute?

RiskRoute takes a `.gpx` file and tells you **what kind of terrain you'll be riding or walking on** — paved road, dirt track/trail, or unknown surface. It does this by matching your route against [OpenStreetMap](https://www.openstreetmap.org/) road data with a single free API call, then displays a colour-coded breakdown right in your terminal.

```
  ════════════════════════════════════════════════════════════
   RISKROUTE — Análisis de Ruta
  ════════════════════════════════════════════════════════════

  Archivo   : cascadas-del-hueznar-anthercas.gpx
  Distancia : 5.53 km

  Carretera    [██████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░]   26.9%   1.49 km
  Camino       [██████████████████████████░░░░░░░░░░░░]   69.0%   3.81 km
  Desconocido  [██░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░]    4.1%   0.23 km

  🔴 ROJO = Carretera    🟢 VERDE = Camino/Sendero    ⬜ BLANCO = Desconocido
```

---

## Features

- **Zero cost by default** — powered by the free [OpenStreetMap Overpass API](https://overpass-api.de/). No accounts, no API keys, no billing required.
- **Optional Google Roads API** — if you already have a Google Maps API key, RiskRoute can use it to recover segments that OSM couldn't classify. Completely optional and not needed for normal use.
- **Minimal API usage** — smart point sampling reduces thousands of GPS points to hundreds, then fires **a single HTTP request** for the entire route.
- **Custom GPX parser** — no third-party parsing library. Uses Python's built-in `xml.etree.ElementTree` and handles both GPX 1.0 and 1.1 namespaces.
- **Custom geometry engine** — Haversine distance and point-to-segment projection implemented from scratch with only Python's `math` module. No `shapely` or `numpy` required.
- **Mirror fallback** — automatically retries against four different Overpass mirrors if the primary server is unavailable.
- **Flexible input** — pass the file as a CLI argument or let the app open a native file-picker dialog.
- **SOLID architecture** — every component has a single responsibility and can be swapped or extended independently.
- **Only 2 external dependencies** — `requests` and `colorama`. That's it.

---

## Quick Start

```bash
# 1 — Clone the repo
git clone https://github.com/JaimeDevCode/RiskRoute.git
cd RiskRoute

# 2 — Install the two dependencies
pip install -r requirements.txt

# 3 — Run (file dialog opens if no argument is given)
python riskroute.py

# Or pass the file directly
python riskroute.py "C:\my_routes\mountain_trail.gpx"
```

> **Requirements:** Python 3.10 or higher. No API key or account needed.

---

## How It Works

```
GPX file
   │
   ▼
 GpxParser                 Built-in xml.etree.ElementTree
   │  extracts trkpt lat/lon/ele/time
   ▼
 PointSampler              Haversine distance (built-in math)
   │  one representative point every 50 m
   │  reduces 2 000 pts → ~400 for a 20 km route
   ▼
 OverpassClient            Single HTTP POST to OpenStreetMap
   │  fetches every highway=* way inside the route bounding box
   │  retries up to 3 different mirrors on failure
   ▼
 OsmRoadClassifier         Bounding-box pre-filter + point-to-segment distance
   │  finds the nearest OSM way within 25 m for each sampled point
   │  assigns: ROAD / PATH / UNKNOWN
   ▼
 RouteAnalyzer             Accumulates Haversine distance per type
   ▼
 ReportRenderer            Coloured ASCII bar + percentages
```

### Surface classification

| Colour | Category | OSM `highway` values |
|--------|----------|----------------------|
| 🔴 Red | **Paved road** | `motorway` `trunk` `primary` `secondary` `tertiary` `residential` `living_street` `service` `road` `unclassified` |
| 🟢 Green | **Track / trail** | `track` `path` `footway` `bridleway` `cycleway` `pedestrian` `steps` |
| ⬜ White | **Unknown** | No OSM way found within 25 m |

---

## Usage

### CLI argument
```bash
python riskroute.py "path/to/your/route.gpx"
```

### File dialog
```bash
python riskroute.py
# A native file picker opens, filtered to *.gpx files.
# Cancelling the dialog exits cleanly.
```

---

## Configuration

All tuneable parameters live in [`src/config.py`](src/config.py):

| Parameter | Default | Description |
|-----------|---------|-------------|
| `DEBUG` | `False` | Save Overpass query and raw responses to `debug/` for troubleshooting |
| `GOOGLE_API_KEY` | `""` | *(Optional)* Google Maps API key — see section below |
| `SAMPLE_DISTANCE_M` | `50.0` | Metres between sampled points. Lower = more detail, more memory |
| `SEARCH_RADIUS_M` | `25.0` | Max distance (m) from a track point to an OSM way to count as a match |
| `BBOX_BUFFER_DEGREES` | `0.005` | ~500 m margin added around the route bounding box in the OSM query |
| `OVERPASS_TIMEOUT_S` | `60` | Server-side query timeout declared in the Overpass QL request |
| `OVERPASS_MIRRORS` | *(4 URLs)* | Ordered list of Overpass API endpoints to try in sequence |

The default mirror order:

| # | Host | Operator |
|---|------|----------|
| 1 | `overpass-api.de` | FOSSGIS e.V. — primary server |
| 2 | `overpass.kumi.systems` | Private.coffee (kumi) |
| 3 | `overpass.private.coffee` | Private.coffee |
| 4 | `overpass.openstreetmap.ru` | openstreetmap.ru |

RiskRoute tries each mirror in order and moves to the next automatically on any error.

---

## Optional: Google Roads API

> **This is completely optional.** RiskRoute works perfectly without it. OSM covers the vast majority of routes worldwide, including rural trails and mountain paths.

### What it does

Google's Roads API is used as a **second pass** after OSM classification. It only processes the points that OSM could not match to any nearby road (the *Unknown* segments). For each of those points, it asks Google whether there is a road at that location:

- If Google can snap the point to a road → reclassified as **Carretera** (Road)
- If Google cannot snap it either → remains **Desconocido** (Unknown)

> **Important:** Google's Roads API **cannot** tell whether a road is paved or a dirt track. It only detects the presence of any road. This is why it is used only as a fallback for Unknown segments — OSM remains the primary and more accurate source for ROAD vs PATH classification.

### When is it useful?

- Routes through areas where OSM data is sparse or outdated
- Regions where Google Maps has better local road coverage than OSM

### Cost

Google Roads API is **not free**. Pricing is ~$10 per 1,000 requests (each request covers up to 100 points). For a typical route, only a handful of Unknown points are re-queried, so the cost is very low — but it is not zero.

| Route | Unknown points | API requests | Estimated cost |
|-------|---------------|--------------|----------------|
| 10 km, good OSM coverage | ~5 | 1 | ~$0.01 |
| 50 km, sparse OSM area | ~80 | 1 | ~$0.01 |
| 200 km, very sparse area | ~400 | 4 | ~$0.04 |

### How to enable it

1. Go to [Google Cloud Console](https://console.cloud.google.com/) and create a project
2. Enable the **Roads API**
3. Create an API key
4. Set it in `src/config.py`:

```python
GOOGLE_API_KEY: str = "YOUR_API_KEY_HERE"
```

That's it. RiskRoute will automatically detect the key and activate the second pass.

---

## Project Structure

```
riskroute.py              ← Entry point
requirements.txt
src/
├── config.py             ← All tuneable constants
├── models.py             ← TrackPoint, OsmWay, AnalysisResult dataclasses
├── road_type.py          ← RoadType enum + OSM tag classification rules
│
├── input/
│   ├── base.py           ← Abstract FileInputProvider
│   ├── cli_input.py      ← Reads sys.argv[1]
│   ├── dialog_input.py   ← tkinter file dialog
│   └── factory.py        ← Picks CLI or dialog based on argv
│
├── gpx/
│   ├── parser.py         ← Custom XML parser (GPX 1.0 & 1.1)
│   ├── sampler.py        ← Distance-based point downsampling
│   └── geometry.py       ← Haversine + point-to-segment distance
│
├── api/
│   └── overpass.py       ← Overpass QL query + mirror fallback
│
├── classification/
│   ├── base.py           ← Abstract RoadClassifier
│   └── osm_classifier.py ← Nearest-way classification with bbox pre-filter
│
├── analysis/
│   └── route_analyzer.py ← Aggregates distance per RoadType
│
└── rendering/
    └── renderer.py       ← Coloured ASCII bar output
```

---

## Why OpenStreetMap and not Google Maps?

Google's Roads API can snap GPS points to roads, but it **does not expose road type** (paved vs. dirt track). Getting that information would require additional Place Details requests — one per road segment — making it both expensive and slow.

OpenStreetMap's `highway` tag provides exactly the classification needed, covers the entire world including rural trails, and its Overpass API is **completely free with no account required**.

---

## Contributing

Contributions are welcome. Some ideas if you want to improve the project:

- Add a `--output json` flag to export results as JSON
- Colour the GPX track segments and export a new GPX with type annotations
- Add elevation profile analysis alongside road type
- Package the project as a `pip`-installable CLI (`pyproject.toml`)

Fork the repo, make your changes, and open a pull request.

---

## License

Distributed under the [MIT License](LICENSE). Free to use, modify, and distribute.

---

<div align="center">

Built with Python · Powered by [OpenStreetMap](https://www.openstreetmap.org/) contributors

</div>
