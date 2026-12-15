"""portal.yaml dice la verdad: versión, DOI, rutas de la API y especies compartidas."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

import trawlkit
from trawlkit.api.app import app

ROOT = Path(__file__).resolve().parents[1]
M = yaml.safe_load((ROOT / "portal.yaml").read_text(encoding="utf-8"))
API = M["interfaces"]["api"]


def test_version_y_doi() -> None:
    cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert M["version"] == trawlkit.__version__ == API["version_api"] == app.version
    assert re.search(rf"^version:\s*{re.escape(M['version'])}\s*$", cff, re.M)
    assert f"## [{M['version']}]" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert re.search(rf"^doi:\s*{re.escape(M['doi'])}\s*$", cff, re.M)


def test_rutas_declaradas_y_cubiertas() -> None:
    rutas = set(app.openapi()["paths"])
    declaradas = {e["ruta"] for e in API["endpoints"]}
    assert declaradas <= rutas
    prefijos = tuple(g["prefijo"] for g in API["grupos"])
    sin_cubrir = {r for r in rutas - declaradas if not r.startswith(prefijos)}
    assert not sin_cubrir, f"Rutas nuevas sin declarar en portal.yaml: {sorted(sin_cubrir)}"


def test_especies_compartidas_existen() -> None:
    datos = yaml.safe_load(
        (ROOT / "src" / "trawlkit" / "data" / "species.yaml").read_text(encoding="utf-8")
    )
    ids = {s["id"] for s in datos["items"]}
    for rel in M["relaciones"]:
        assert set(rel["codigos"]) <= ids
