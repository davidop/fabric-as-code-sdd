"""Lee la especificación. Es el único módulo que conoce su ubicación."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SPEC_DIR = ROOT / "specs" / "001-ventas-contoso"
ITEM_ROOT = ROOT / "fabric-src"


def load_solution() -> dict:
    return yaml.safe_load((SPEC_DIR / "solution.yml").read_text(encoding="utf-8"))


def workspace_name(solution: dict, environment: str) -> str:
    environments = solution["environments"]
    if environment not in environments:
        raise SystemExit(f"Entorno '{environment}' no definido en solution.yml. Opciones: {', '.join(environments)}")
    return environments[environment]["workspace"]


def item_types(solution: dict) -> list[str]:
    return sorted({item["type"] for item in solution["items"]})
