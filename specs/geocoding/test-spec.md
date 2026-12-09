# CONN-WORLD-REFERENCE-MCP-GEODATA — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-WORLD-REFERENCE-MCP-GEODATA-R001` | `tests/test_api_geocoding.py::test_photon_search_maps_fields` | The fixture's Photon features normalize to candidates with `place_ref`, name, kind, coordinates and country. |
| T-002 | `CONN-WORLD-REFERENCE-MCP-GEODATA-R001` | `tests/test_api_geocoding.py::test_the_tool_refuses_an_empty_query` | The tool raises the typed empty-query error; the served surface refuses. |
| T-003 | `CONN-WORLD-REFERENCE-MCP-GEODATA-R001` | `tests/test_api_geocoding.py::test_the_tool_refuses_an_over_long_query` | A query over 200 characters refuses before any request leaves the process. |
| T-004 | `CONN-WORLD-REFERENCE-MCP-GEODATA-R002` | `tests/test_api_geocoding.py::test_nominatim_search_maps_fields` | The fixture's Nominatim rows normalize to the same candidate shape and the same `place_ref` identity space. |
| T-005 | `CONN-WORLD-REFERENCE-MCP-GEODATA-R002` | `tests/test_api_geocoding.py::test_the_search_falls_back_to_nominatim_when_photon_has_no_candidates` | An empty Photon answer with a configured fallback answers from Nominatim, naming the source. |
| T-006 | `CONN-WORLD-REFERENCE-MCP-GEODATA-R002` | `tests/test_api_geocoding.py::test_the_fallback_stays_disabled_until_the_operator_configures_it` | With no configured endpoint the tool never builds a Nominatim client. |
| T-010 | `CONN-WORLD-REFERENCE-MCP-GEODATA-R002` | `tests/test_api_geocoding.py::test_the_tool_uses_the_configured_nominatim_fallback` | With the endpoint configured the served tool hands the paced Nominatim fallback client to the search — the configured counterpart to T-006. |
| T-007 | `CONN-WORLD-REFERENCE-MCP-GEODATA-R003` | `tests/test_api_geocoding.py::test_the_declared_source_maps_onto_the_core_place_class` | The source declaration reads `places` by `place_ref` and hints `Place`. |
| T-008 | `CONN-WORLD-REFERENCE-MCP-GEODATA-R003` | `tests/test_api_geocoding.py::test_the_ontology_declares_no_place_class` | The connector ontology declares bookkeeping only; `Place` stays medulla-owned. |
| T-009 | `CONN-WORLD-REFERENCE-MCP-GEODATA-R004` | `tests/test_api_geocoding.py::test_the_surface_models_places_not_people` | No source hints a person class; the prompt and skill state the boundary. |

## Negative and boundary cases

Each proving test above includes the refusal or error case that its row names. A vendor outage or an unauthorised call must return the SDK typed error.

## Quality and release proof

Run `uv run pytest tests` and `pre-commit run --all-files` from the repository root. A planned test is added by the code change that lands the row.
