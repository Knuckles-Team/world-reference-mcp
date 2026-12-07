# CONN-WORLD-REFERENCE-MCP-GEODATA — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

This plan states how `world-reference-mcp` delivers the rows of `CONN-WORLD-REFERENCE-MCP-GEODATA`. The live caller is the `world-reference-mcp` console script. The owner is the `world_reference_mcp` package. The rows reuse the SDK governed client, the SDK rate limiter and the existing Wikidata alignment stream, and add no second authority.

## Technical Context

- **Language/Version**: Python >=3.12, <3.15
- **Primary Dependencies**: scion-sdk[mcp]; fastmcp; httpx; further pins in `pyproject.toml`
- **Storage**: N/A, the connector keeps no store of its own
- **Testing**: pytest; each row names the proving test as `path::name`
- **Target Platform**: Linux container and stdio or streamable HTTP MCP clients
- **Project Type**: connector
- **Performance Goals**: N/A, the vendor services set the latency
- **Constraints**: vendor calls go through the SDK governed client; no connector-local transport; the Nominatim fallback is operator-selected and disabled by default
- **Scale/Scope**: 4 active rows in this spec

## Constitution Check

- Organization constitution 1.5.0, spec-first change: pass. Every behaviour is a row of this spec with a bound test.
- Repository article R-I, connector scope: pass. The rows stay inside this connector's vendor surfaces and reuse the SDK for shared capabilities.

## Project Structure

- `world_reference_mcp/config.py` (existing — gains the PHOTON and NOMINATIM endpoints)
- `world_reference_mcp/errors.py` (existing — gains `EmptyPlaceQueryError`)
- `world_reference_mcp/api/geocoding.py` (new)
- `world_reference_mcp/mcp/tools_geocoding.py` (new)
- `world_reference_mcp/mcp/clients.py` (existing — gains the photon and nominatim endpoints)
- `world_reference_mcp/tools.py` (existing — registers the geocoding family)
- `world_reference_mcp/connector_sources.py` (existing — gains the source declaration)
- `world_reference_mcp/connector_contracts.py` (existing — gains the contract, link, location and role)
- `world_reference_mcp/prompts/world-reference-geographer.json` (new)
- `world_reference_mcp/skills/world-reference-geocoding/SKILL.md` (new)
- `tests/test_api_geocoding.py` (new)
- `tests/fixtures/geocoding_photon.json`, `tests/fixtures/geocoding_nominatim.json` (new)

## Phase 0: Research

No unknowns. The Photon and Nominatim request shapes are the documented public APIs; the GEV source list fixes the courtesy lines (fair use on Photon; one request at a time at least 1.1 s apart, identifying user agent and an operator-selected endpoint on Nominatim). The caller chain of each row was read from the code.

## Phase 1: Design

### Existing system and reuse

The package already ships the family pattern: one `api/` module per vendor, one `mcp/tools_*.py` registration module, one `_Endpoint` per vendor in `Clients`, one source declaration per tool, and one persona prompt plus skill per family. The geocoding family joins the pattern unchanged. The Wikidata alignment stream (`wikidata_alignment_search`, entity type `country`, P297) is reused as-is (D4); no new query shape is added.

### Architecture

`api/geocoding.py` normalizes both sources to one candidate shape with the `place_ref` identity rule (`osm:<type>/<id>`). `mcp/tools_geocoding.py` registers the one tool: Photon first, the operator-selected Nominatim fallback when Photon answers empty and an endpoint is configured. `Clients` gains two paced endpoints; the SDK limiter keeps each host's courtesy interval.

### Interfaces and data model

The tool returns `{"query": ..., "source": ..., "places": [...]}`; each place carries `place_ref`, `source`, `name`, `kind`, `latitude`, `longitude`, `country`, `countrycode`. The source declaration reads `records_path="places"` with `id_field="place_ref"` and `ontology_class="Place"`.

### Live integration path

A caller invokes `geocode_place_search`; the tool paces the Photon client, searches, falls back to the Nominatim client only when configured and Photon is empty, and returns the normalized answer. The SDK serves the tool, the source declaration, the contracts, the geographer prompt and the geocoding skill as typed MCP content.

### Quality and release gates

Run `uv run pytest` and the repository pre-commit hooks.

### Risks, alternatives, and decisions

- Decision: one tool with an internal source cascade, not two tools — the caller asks one question ("where is X"); the source cascade is an implementation detail the answer names.
- Decision: Nominatim disabled by default (GEV parity) — the public instance is an operator's explicit choice, never a silent default.
- Decision: `place_ref` is the OpenStreetMap identity space — the same place read from Photon and Nominatim keeps one identity, which is the entity-resolution rule the geospatial rollup lives by.
- Risk: Photon's public instance changes. Mitigation: the operator-selectable base URL and the typed refusals keep the failure legible; the fallback is the operator's to configure.

## Phase 2: Task approach

`tasks.md` holds one task per row, producer first. Rows that depend on none run in parallel. A task is checked when its `Spec:` trailer is on the default branch.

## Complexity Tracking

None. The constitution check passed.

## Build contract

- `pre-commit run --all-files` runs ruff check, ruff format, the shared `connector-standard`, `spec`, `secrets` and `dependency-readiness` gates at the pinned shared revision.
- `uv run pytest tests` runs the proving tests; the shared complexity, duplication and KISS gates apply their org thresholds and this repository sets no local override.
- A change adds no scanner suppression and no duplicate implementation of an SDK helper.

## Production caller chain

- `CONN-WORLD-REFERENCE-MCP-GEODATA-R001`: the served tool `geocode_place_search` (`world_reference_mcp/mcp/tools_geocoding.py`) calls `search_photon` (`world_reference_mcp/api/geocoding.py`) over the paced Photon client (`world_reference_mcp/mcp/clients.py`).
- `CONN-WORLD-REFERENCE-MCP-GEODATA-R002`: the same tool calls `search_places` (`world_reference_mcp/api/geocoding.py`), which falls back to `search_nominatim` over the paced Nominatim client only when `config.NOMINATIM.base_url` is set; the bound test `test_the_tool_uses_the_configured_nominatim_fallback` proves the configured path hands the fallback client to the search, pairing with the unset-path test T-006.
- `CONN-WORLD-REFERENCE-MCP-GEODATA-R003`: the SDK `load_declaration` reads `world_reference_mcp/connector_sources.py::SOURCES`; certification resolves the `Place` hint against the packaged core ontology.
- `CONN-WORLD-REFERENCE-MCP-GEODATA-R004`: the geographer prompt and the geocoding skill carry the boundary into every served surface.

## Cross-repo seams

- Binds the medulla contract `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md` (MEDULLA-GEOSPATIAL-R001): the hint names the core `Place` class, declared once in core-foundation-v1 and reused by geospatial-v1; the connector never re-declares it.
- Binds the scion-sdk contract `specs/scion-source-ingest/contracts/geospatial-live-feed.md` (SCION-SOURCE-INGEST-R018): the source declaration follows the family convention.
- Place-level Wikidata QID alignment is a named follow-on row; this area reuses the existing country alignment (P297) per D4.
