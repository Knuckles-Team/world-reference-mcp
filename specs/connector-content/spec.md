# CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT — The connector serves its packaged content

Owner: world-reference-mcp. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `world-reference-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Delivery mapping

Component: world-reference-mcp connector
Part: conn.knowledge.world-reference-mcp — world-reference-mcp

Code: ../../world_reference_mcp/__init__.py

## Why a new spec

Searched `specs/` of `world-reference-mcp` with `git grep` for the terms of this spec. No other spec of this repository owns the capability, so this spec owns it.

## User Scenarios & Testing

### User Story 1 - Default content (Priority: P1)

The fleet operator and the engine rely on this behaviour of `world-reference-mcp`: `pyproject.toml` declares `world-reference-mcp` as the single `scion_sdk.connector` entry point. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `world-reference-mcp` connector built from the default branch, **When** `tests/test_default_content_surfaces.py::test_default_content_surfaces` runs, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.

### Edge Cases

- The vendor service is unreachable or rejects the credential: the connector returns the SDK typed error and never a partial result.
- An argument outside the documented inputs is refused with the SDK typed refusal and causes no effect on the vendor service.

## Requirements

- **FR-001**: Default content. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R001`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R001`.

## Assumptions

- The `world-reference-mcp` package keeps the entry point and module layout named in the rows.
- The shared SDK supplies the transport, authentication, retry and certification helpers the rows reuse.

## Cross-connector use cases

World reference data joins other connectors through shared reference keys.

### CQ-1 Which taxon does an observation of an organism refer to?

- Join keys: organism observation and taxon identifiers served by the taxonomy and observation sources
- OWL: OrganismObservation observedTaxon Taxon
- SHACL: every organism observation names a taxon identifier
- UQL: SELECT ?o ?t WHERE { ?o a wr:OrganismObservation ; wr:observedTaxon ?t }

### CQ-2 Which weather observation covers a given place and day?

- Join keys: place references and observation dates
- OWL: WeatherObservation observedAt Place
- SHACL: every weather observation carries a date and a station or coordinates
- UQL: SELECT ?w ?p WHERE { ?w a wr:WeatherObservation ; wr:observedAt ?p }

### CQ-3 Which reference food supplies a nutrient a meal plan requires?

- Join keys: food identifiers and nutrient names
- OWL: FoodCompositionRecord hasNutrient Nutrient
- SHACL: every food record names its nutrients
- UQL: SELECT ?f ?n WHERE { ?f a wr:FoodCompositionRecord ; wr:hasNutrient ?n }

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R001` | plan.md Production caller chain | T-001 | tests/test_default_content_surfaces.py::test_default_content_surfaces |

Cross-repo ID: PIPE-PAGES-R071 (pipelines' video hosting rule — the release-asset publication of CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R005; it resolves against pipelines' main when its hosting PR merges).
