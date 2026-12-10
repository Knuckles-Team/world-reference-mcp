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

## User Scenarios & Testing

### User Story 1 - Keyless place search (Priority: P1)

An agent turns a place name into normalized candidates from the keyless primary geocoder. Each candidate carries a stable `place_ref` and names the source that answered. This story is proven on its own.

**Acceptance Scenarios**:

1. **Given** the `world-reference-mcp` connector built from the default branch, **When** `geocode_place_search` runs a valid query, **Then** `tests/test_api_geocoding.py::test_photon_search_maps_fields` passes.
2. **Given** an empty query or a query over 200 characters, **When** the tool runs, **Then** it refuses with a typed reason, and `tests/test_api_geocoding.py::test_the_tool_refuses_an_empty_query` and `tests/test_api_geocoding.py::test_the_tool_refuses_an_over_long_query` pass.

### User Story 2 - Operator-selected fallback (Priority: P2)

A deployment operator enables the fallback geocoder explicitly. Until then the tool answers from the primary source only.

**Acceptance Scenarios**:

1. **Given** no configured fallback endpoint, **When** the primary source answers empty, **Then** the tool returns the empty answer with its source named, and `tests/test_api_geocoding.py::test_the_fallback_stays_disabled_until_the_operator_configures_it` passes.
2. **Given** a configured fallback endpoint, **When** the primary source answers empty, **Then** the tool answers from the fallback in the same identity space, and `tests/test_api_geocoding.py::test_the_search_falls_back_to_nominatim_when_photon_has_no_candidates`, `tests/test_api_geocoding.py::test_the_tool_uses_the_configured_nominatim_fallback` and `tests/test_api_geocoding.py::test_nominatim_search_maps_fields` pass.

### User Story 3 - Candidates map onto the core place class (Priority: P2)

A steward of the world model ingests candidates as the core `Place` class, which the connector's ontology never redeclares.

**Acceptance Scenarios**:

1. **Given** the declared source `place_reference_search`, **When** the declaration loads, **Then** `tests/test_api_geocoding.py::test_the_declared_source_maps_onto_the_core_place_class` and `tests/test_api_geocoding.py::test_the_ontology_declares_no_place_class` pass.

### User Story 4 - Places, never people (Priority: P1)

The geocoding surface models named places and asset locations only.

**Acceptance Scenarios**:

1. **Given** the geocoding surface, its prompts and its skill, **When** the surface is inspected, **Then** no stream maps onto a person class, and `tests/test_api_geocoding.py::test_the_surface_models_places_not_people` passes.

### Edge Cases

- Both sources answer empty: the tool returns the empty answer with its source named and never invents a place.
- The fallback endpoint value is unset, empty or invalid: the fallback stays disabled.
- A limit outside 1..100 is refused with a typed reason and makes no outbound call.
- The upstream service is unreachable: the connector returns the SDK typed error and never a partial result.

## Requirements

- **FR-001**: Keyless place search. Rows: `CONN-WORLD-REFERENCE-MCP-GEODATA-R001`.
- **FR-002**: Operator-selected fallback. Rows: `CONN-WORLD-REFERENCE-MCP-GEODATA-R002`.
- **FR-003**: Mapping onto the core place class. Rows: `CONN-WORLD-REFERENCE-MCP-GEODATA-R003`.
- **FR-004**: Places, never people. Rows: `CONN-WORLD-REFERENCE-MCP-GEODATA-R004`.

## Success Criteria

- **SC-001**: Every test named in the acceptance scenarios above passes. Rows: `CONN-WORLD-REFERENCE-MCP-GEODATA-R001`, `CONN-WORLD-REFERENCE-MCP-GEODATA-R002`, `CONN-WORLD-REFERENCE-MCP-GEODATA-R003`, `CONN-WORLD-REFERENCE-MCP-GEODATA-R004`.

## Assumptions

- The primary geocoder stays keyless under its fair-use terms, and its data licence stays ODbL 1.0.
- The shared SDK supplies the paced HTTP client, the source declaration loader and the typed errors the rows reuse.
