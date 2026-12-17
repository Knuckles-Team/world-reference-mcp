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
- **FR-002**: Environment analyst agent. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R004`.
- **FR-003**: Geographer agent. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R005`.
- **FR-004**: Nutrition analyst agent: report the nutrient composition of foods from USDA FoodData Central. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R006`.
- **FR-005**: World reference operator agent. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R007`.
- **FR-006**: Taxonomist agent. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R008`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R001`.
- **SC-002**: The prompt `world-reference-environment-analyst` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R004`.
- **SC-003**: The prompt `world-reference-geographer` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R005`.
- **SC-004**: The prompt `world-reference-nutrition-analyst` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R006`.
- **SC-005**: The prompt `world-reference-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R007`.
- **SC-006**: The prompt `world-reference-taxonomist` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R008`.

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
| FR-002 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R004` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R005` | [plan.md](plan.md) | T-003 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R006` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R007` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R008` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
