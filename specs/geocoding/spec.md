# CONN-WORLD-REFERENCE-MCP-GEODATA — Place search and place alignment

Owner: world-reference-mcp. Cross-repo IDs: `MEDULLA-GEOSPATIAL-R001` (the vocabulary the candidates map onto), `SCION-SOURCE-INGEST-R018` (the adapter family convention the source declaration follows).

## Purpose and user stories

As an agent operating the fleet, I want to turn a place name into a stable place reference — coordinates, kind, country and one identity that survives the source — so that world queries, hazard cards and event places resolve to one `Place` instead of a string that differs per feed.

As a deployment operator, I want the keyless Photon geocoder as the default floor and the Nominatim fallback to stay operator-selected, so that the fleet's place search works out of the box and never leans on a public service the operator has not authorised.

As a steward of the world model, I want every place candidate to name the source that answered and to carry the dataset's licence posture, so that the evidence spine keeps provenance and the ethics line (places, never people) holds.

## Why a new spec

Search: `specs/` held `http` and `connector-content`. No local spec owns place search or place alignment. Geocoding is a new capability for this repository, and D4 (locked 2026-12-06) extends this repo rather than creating a new one: the Wikidata alignment this area reuses already lives here. The geospatial vocabulary the candidates map onto is owned by medulla (the core place class geospatial-v1 reuses); the adapter family convention is owned by scion-sdk.

## Scope and interfaces

Owned behavior: the `geocode_place_search` tool (`world_reference_mcp/mcp/tools_geocoding.py`), its two sources (Photon keyless primary; operator-selected Nominatim fallback), the candidate normalization and identity rule (`world_reference_mcp/api/geocoding.py`), the source declaration (`world_reference_mcp/connector_sources.py`), the surface contracts, the geographer persona and the geocoding skill.

Non-goals: the geospatial vocabulary itself (medulla); certification-time resolution of the `Place` hint (the engine); place-level Wikidata QID alignment (a named follow-on row — this area reuses the existing country alignment); Google Geocoding (proprietary, operator key — keyless-first ordering excludes it).

## Open questions

None.

## Delivery mapping

Component: world-reference-mcp connector, geocoding family.
Part: conn.knowledge.world-reference-mcp — world-reference-mcp
