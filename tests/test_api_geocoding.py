"""Geocoding API-layer and tool tests against recorded fixtures. No live network."""

from __future__ import annotations

import importlib
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastmcp import Client, FastMCP
from fastmcp.exceptions import ToolError

from tests.conftest import json_response, load_fixture, mock_client
from world_reference_mcp import config
from world_reference_mcp.api import geocoding
from world_reference_mcp.api.geocoding import (
    search_nominatim,
    search_photon,
    search_places,
)
from world_reference_mcp.connector_contracts import LOCATIONS
from world_reference_mcp.connector_sources import SOURCES
from world_reference_mcp.mcp.clients import Clients
from world_reference_mcp.mcp.tools_geocoding import register_geocoding_tools

PACKAGE = "world_reference_mcp"
ROOT = Path(list(importlib.import_module(PACKAGE).__path__)[0])


def _source_entries() -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for declaration in SOURCES:
        for value in declaration.values():
            if isinstance(value, list):
                entries.extend(entry for entry in value if isinstance(entry, dict))
    return entries


def _geocoding_entry() -> dict[str, Any]:
    (entry,) = [
        entry for entry in _source_entries() if entry["tool"] == "geocode_place_search"
    ]
    return entry


# spec: CONN-WORLD-REFERENCE-MCP-GEODATA-R001
@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-GEODATA-R001")
@pytest.mark.asyncio
async def test_photon_search_maps_fields() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api"
        assert request.url.params["q"] == "Berlin"
        return json_response(load_fixture("geocoding_photon.json"))

    async with mock_client("https://photon.komoot.io", handler) as client:
        document = await search_photon(client, query="Berlin", limit=5)

    assert document["source"] == "photon"
    (place,) = document["places"]
    assert place["place_ref"] == "osm:node/278374573"
    assert place["name"] == "Berlin"
    assert place["kind"] == "city"
    assert place["latitude"] == pytest.approx(52.52)
    assert place["longitude"] == pytest.approx(13.405)
    assert place["country"] == "Germany"
    assert place["countrycode"] == "DE"


# spec: CONN-WORLD-REFERENCE-MCP-GEODATA-R001
@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-GEODATA-R001")
@pytest.mark.asyncio
async def test_the_tool_refuses_an_empty_query() -> None:
    mcp = FastMCP("test")
    register_geocoding_tools(mcp, Clients())
    async with Client(mcp) as client:
        with pytest.raises(ToolError, match="name a place"):
            await client.call_tool("geocode_place_search", {"query": "   "})


# spec: CONN-WORLD-REFERENCE-MCP-GEODATA-R001
@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-GEODATA-R001")
@pytest.mark.asyncio
async def test_the_tool_refuses_an_over_long_query() -> None:
    mcp = FastMCP("test")
    register_geocoding_tools(mcp, Clients())
    async with Client(mcp) as client:
        with pytest.raises(ToolError, match="200 characters"):
            await client.call_tool("geocode_place_search", {"query": "x" * 201})


# spec: CONN-WORLD-REFERENCE-MCP-GEODATA-R002
@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-GEODATA-R002")
@pytest.mark.asyncio
async def test_nominatim_search_maps_fields() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/search"
        assert request.url.params["format"] == "jsonv2"
        return json_response(load_fixture("geocoding_nominatim.json"))

    async with mock_client("https://nominatim.example.org", handler) as client:
        document = await search_nominatim(client, query="Berlin", limit=5)

    assert document["source"] == "nominatim"
    (place,) = document["places"]
    # The same place keeps one identity across sources: the OpenStreetMap
    # identity space, never the per-source arrival.
    assert place["place_ref"] == "osm:node/278374573"
    assert place["name"] == "Berlin"
    assert place["kind"] == "city"
    assert place["latitude"] == pytest.approx(52.5200066)
    assert place["longitude"] == pytest.approx(13.404954)
    assert place["country"] == "Germany"
    assert place["countrycode"] == "de"


# spec: CONN-WORLD-REFERENCE-MCP-GEODATA-R002
@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-GEODATA-R002")
@pytest.mark.asyncio
async def test_the_search_falls_back_to_nominatim_when_photon_has_no_candidates() -> (
    None
):
    def photon_empty(request: httpx.Request) -> httpx.Response:
        return json_response({"type": "FeatureCollection", "features": []})

    def nominatim_hit(request: httpx.Request) -> httpx.Response:
        return json_response(load_fixture("geocoding_nominatim.json"))

    async with (
        mock_client("https://photon.komoot.io", photon_empty) as photon,
        mock_client("https://nominatim.example.org", nominatim_hit) as nominatim,
    ):
        document = await search_places(
            photon, query="Berlin", limit=5, fallback_client=nominatim
        )

    assert document["source"] == "nominatim"
    assert document["places"]
    assert document["places"][0]["place_ref"] == "osm:node/278374573"


# spec: CONN-WORLD-REFERENCE-MCP-GEODATA-R002
@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-GEODATA-R002")
@pytest.mark.asyncio
async def test_the_fallback_stays_disabled_until_the_operator_configures_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: dict[str, Any] = {}

    async def fake_search_places(
        client: httpx.AsyncClient,
        *,
        query: str,
        limit: int,
        fallback_client: httpx.AsyncClient | None = None,
    ) -> dict[str, Any]:
        seen["fallback_client"] = fallback_client
        return {"source": "photon", "places": []}

    monkeypatch.setattr(config, "NOMINATIM", replace(config.NOMINATIM, base_url=""))
    monkeypatch.setattr(geocoding, "search_places", fake_search_places)

    mcp = FastMCP("test")
    register_geocoding_tools(mcp, Clients())
    async with Client(mcp) as client:
        await client.call_tool("geocode_place_search", {"query": "Berlin"})

    assert seen["fallback_client"] is None


# spec: CONN-WORLD-REFERENCE-MCP-GEODATA-R002
@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-GEODATA-R002")
@pytest.mark.asyncio
async def test_the_tool_uses_the_configured_nominatim_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: dict[str, Any] = {}

    async def fake_search_places(
        client: httpx.AsyncClient,
        *,
        query: str,
        limit: int,
        fallback_client: httpx.AsyncClient | None = None,
    ) -> dict[str, Any]:
        seen["fallback_client"] = fallback_client
        return {"source": "photon", "places": []}

    monkeypatch.setattr(
        config,
        "NOMINATIM",
        replace(config.NOMINATIM, base_url="https://nominatim.example.org"),
    )
    monkeypatch.setattr(geocoding, "search_places", fake_search_places)

    mcp = FastMCP("test")
    register_geocoding_tools(mcp, Clients())
    async with Client(mcp) as client:
        await client.call_tool("geocode_place_search", {"query": "Berlin"})

    assert seen["fallback_client"] is not None


# spec: CONN-WORLD-REFERENCE-MCP-GEODATA-R003
@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-GEODATA-R003")
def test_the_declared_source_maps_onto_the_core_place_class() -> None:
    entry = _geocoding_entry()

    assert entry["record_type"] == "place"
    assert entry["id_field"] == "place_ref"
    assert entry["records_path"] == "places"
    assert entry["title_field"] == "name"
    assert entry["preset"]["ontology_class"] == "Place"


# spec: CONN-WORLD-REFERENCE-MCP-GEODATA-R003
@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-GEODATA-R003")
def test_the_ontology_declares_no_place_class() -> None:
    body = (ROOT / "ontology" / "world_reference.ttl").read_text(encoding="utf-8")

    for domain_class in (":Place a", ":Fix a", ":Aircraft a", ":Person a"):
        assert domain_class not in body, f"the connector re-declares {domain_class}"


# spec: CONN-WORLD-REFERENCE-MCP-GEODATA-R004
@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-GEODATA-R004")
def test_the_surface_models_places_not_people() -> None:
    entry = _geocoding_entry()
    assert "person" not in entry["preset"]["ontology_class"].lower()
    for location in LOCATIONS:
        if location.name == "place-reference-search":
            assert all("person" not in held.lower() for held in location.holds)
    prompt = json.loads(
        (ROOT / "prompts" / "world-reference-geographer.json").read_text(
            encoding="utf-8"
        )
    )
    assert any(
        "never people" in line for line in prompt["agent"]["guardrails"]["never"]
    )
    skill = (ROOT / "skills" / "world-reference-geocoding" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "never people" in skill
