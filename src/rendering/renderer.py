from __future__ import annotations

import os

import colorama
from colorama import Fore, Style

from src.models import AnalysisResult

colorama.init(autoreset=True)

_BAR_WIDTH = 38
_BLOCK = "█"
_EMPTY = "░"


def _bar(pct: float, color: str) -> str:
    filled = round(_BAR_WIDTH * pct / 100.0)
    filled = max(0, min(_BAR_WIDTH, filled))
    return color + _BLOCK * filled + Style.RESET_ALL + _EMPTY * (_BAR_WIDTH - filled)


def _row(label: str, pct: float, km: float, color: str) -> str:
    bar = _bar(pct, color)
    return f"  {color}{label:<12}{Style.RESET_ALL} [{bar}]  {pct:5.1f}%   {km:.2f} km"


class ReportRenderer:
    """Renders the analysis result to stdout with ANSI colours."""

    def render(self, result: AnalysisResult) -> None:
        filename = os.path.basename(result.gpx_filename)
        divider = "═" * 60

        print()
        print(f"  {divider}")
        print(f"   RISKROUTE — Análisis de Ruta")
        print(f"  {divider}")
        print()
        print(f"  Archivo   : {filename}")
        print(f"  Distancia : {result.total_km:.2f} km")
        print()

        print(_row("Carretera",   result.road_pct,    result.road_km,    Fore.RED))
        print(_row("Camino",      result.path_pct,    result.path_km,    Fore.GREEN))
        print(_row("Desconocido", result.unknown_pct, result.unknown_km, Fore.WHITE))

        print()
        legend = (
            f"  {Fore.RED}{_BLOCK} ROJO{Style.RESET_ALL} = Carretera    "
            f"{Fore.GREEN}{_BLOCK} VERDE{Style.RESET_ALL} = Camino/Sendero    "
            f"{Fore.WHITE}{_BLOCK} BLANCO{Style.RESET_ALL} = Desconocido"
        )
        print(legend)
        print()
