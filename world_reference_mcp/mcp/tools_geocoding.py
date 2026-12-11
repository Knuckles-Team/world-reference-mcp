"""MCP tools backing the geocoding family (CONN-WORLD-REFERENCE-MCP-GEODATA)."""

from __future__ import annotations

from typing import Any

from fastmcp import FastMCP
from scion_sdk.exceptions import RefusalError

from world_reference_mcp import config
from world_reference_mcp.api import geocoding
from world_reference_mcp.api.geocoding import MAX_LIMIT, MAX_QUERY_LENGTH
from world_reference_mcp.errors import EmptyPlaceQueryError
from world_reference_mcp.mcp.clients import Clients

READ_ONLY = {"readOnlyHint": True, "idempotentHint": True, "openWorldHint": True}


def register_geocoding_tools(mcp: FastMCP, clients: Clients) -> None:
    """Register the place-search tool."""

    @mcp.tool(tags={"geocoding"}, annotations=READ_ONLY)
    async def geocode_place_search(query: str, limit: int = 10) -> dict[str, Any]:
        """Search places by name through the keyless Photon geocoder.

        When Photon answers with no candidates and the operator has
        configured ``WORLD_REFERENCE_NOMINATIM_BASE_URL``, the search falls
        back to that Nominatim endpoint. Every candidate names its
        ``place_ref`` (the OpenStreetMap identity), name, kind, coordinates
        and country, and the answer names the source that answered. Never
        invent a place the sources do not report.
        """
        text = query.strip()
        if not text:
            raise EmptyPlaceQueryError("a place search must name a place")
        if len(text) > MAX_QUERY_LENGTH:
            raise RefusalError(
                "INVALID_ARGUMENT", f"the query exceeds {MAX_QUERY_LENGTH} characters"
            )
        if not 1 <= limit <= MAX_LIMIT:
            raise RefusalError(
                "INVALID_ARGUMENT", f"limit {limit} is outside 1..{MAX_LIMIT}"
            )
        client = await clients.photon.paced_client()
        fallback = None
        if config.NOMINATIM.base_url:
            fallback = await clients.nominatim.paced_client()
        document = await geocoding.search_places(
            client, query=text, limit=limit, fallback_client=fallback
        )
        return {"query": text, **document}
