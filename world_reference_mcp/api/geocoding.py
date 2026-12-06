"""Photon and Nominatim place search: the geocoding family's two sources.

Photon (komoot) is the keyless primary; the operator-selected Nominatim
endpoint is the bounded fallback (unset disables it — the GEV courtesy line).
Both sources normalize to one candidate shape whose ``place_ref`` identity is
the OpenStreetMap identity space (``osm:<type>/<id>``), so the same place
read from either source keeps one identity — the entity-resolution rule the
geospatial rollup lives by. A place is never invented: a search both sources
answer empty returns the empty answer with its source named.
"""

from __future__ import annotations

from typing import Any

import httpx

__all__ = [
    "MAX_LIMIT",
    "MAX_QUERY_LENGTH",
    "search_nominatim",
    "search_photon",
    "search_places",
]

#: The longest query text the surface accepts (GEV's suggester cap).
MAX_QUERY_LENGTH = 200
#: The bounding result count the surface accepts.
MAX_LIMIT = 100


def _coordinate(value: Any) -> float | None:
    """One source coordinate as a float; an unreadable coordinate stays None."""
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def _photon_candidate(feature: dict[str, Any]) -> dict[str, Any]:
    """One Photon GeoJSON feature as one place candidate."""
    properties = feature.get("properties") or {}
    coordinates = (feature.get("geometry") or {}).get("coordinates") or []
    osm_type = properties.get("osm_type") or "node"
    osm_id = properties.get("osm_id")
    return {
        "place_ref": f"osm:{osm_type}/{osm_id}" if osm_id is not None else None,
        "source": "photon",
        "name": properties.get("name")
        or properties.get("city")
        or properties.get("country"),
        "kind": properties.get("osm_value") or properties.get("osm_key"),
        "latitude": _coordinate(coordinates[1]) if len(coordinates) > 1 else None,
        "longitude": _coordinate(coordinates[0]) if coordinates else None,
        "country": properties.get("country"),
        "countrycode": properties.get("countrycode"),
    }


def _nominatim_candidate(row: dict[str, Any]) -> dict[str, Any]:
    """One Nominatim jsonv2 row as one place candidate."""
    osm_type = row.get("osm_type") or "node"
    osm_id = row.get("osm_id")
    address = row.get("address") or {}
    return {
        "place_ref": f"osm:{osm_type}/{osm_id}"
        if osm_id is not None
        else f"nominatim:{row.get('place_id')}",
        "source": "nominatim",
        "name": row.get("name") or row.get("display_name"),
        "kind": row.get("type") or row.get("addresstype"),
        "latitude": _coordinate(row.get("lat")),
        "longitude": _coordinate(row.get("lon")),
        "country": address.get("country"),
        "countrycode": address.get("country_code"),
    }


async def search_photon(
    client: httpx.AsyncClient, *, query: str, limit: int
) -> dict[str, Any]:
    """One Photon place search, normalized."""
    response = await client.get(
        "/api", params={"q": query, "limit": limit, "lang": "en"}
    )
    response.raise_for_status()
    features = (response.json() or {}).get("features") or ()
    return {"source": "photon", "places": [_photon_candidate(f) for f in features]}


async def search_nominatim(
    client: httpx.AsyncClient, *, query: str, limit: int
) -> dict[str, Any]:
    """One Nominatim place search, normalized into the same candidate shape."""
    response = await client.get(
        "/search", params={"q": query, "format": "jsonv2", "limit": limit}
    )
    response.raise_for_status()
    rows = response.json() or ()
    return {
        "source": "nominatim",
        "places": [_nominatim_candidate(row) for row in rows],
    }


async def search_places(
    client: httpx.AsyncClient,
    *,
    query: str,
    limit: int,
    fallback_client: httpx.AsyncClient | None = None,
) -> dict[str, Any]:
    """Photon first; the operator-selected Nominatim endpoint when Photon
    answers with no candidates. A place is never invented: an empty answer
    from both sources is returned as the empty answer, with its source named.
    """
    document = await search_photon(client, query=query, limit=limit)
    if not document["places"] and fallback_client is not None:
        document = await search_nominatim(
            fallback_client, query=query, limit=limit
        )
    return document
