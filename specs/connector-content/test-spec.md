# CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py::test_default_content_surfaces` | `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. |
| T-002 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R004` | `tests/test_agent_rows.py` | The prompt `world-reference-environment-analyst` has exactly one row and the row names only tools the prompt holds. |
| T-003 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R005` | `tests/test_agent_rows.py` | The prompt `world-reference-geographer` has exactly one row and the row names only tools the prompt holds. |
| T-004 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R006` | `tests/test_agent_rows.py` | The prompt `world-reference-nutrition-analyst` has exactly one row and the row names only tools the prompt holds. |
| T-005 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R007` | `tests/test_agent_rows.py` | The prompt `world-reference-operator` has exactly one row and the row names only tools the prompt holds. |
| T-006 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R008` | `tests/test_agent_rows.py` | The prompt `world-reference-taxonomist` has exactly one row and the row names only tools the prompt holds. |
| T-007 | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R009` | `tests/test_connector_declaration.py::test_the_declaration_names_only_what_the_connector_serves` | Test: every named tool and parameter is served. |

## Negative and boundary cases

Each proving test above includes the refusal or error case that its row names. A vendor outage or an unauthorised call must return the SDK typed error.

## Quality and release proof

Run `uv run pytest tests` and `pre-commit run --all-files` from the repository root. A planned test is added by the code change that lands the row.

## Row test entries

- `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R002`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R003`: `tests/test_source_field_maps.py::test_every_source_declares_its_own_field_map_on_its_id_field`, `tests/test_source_field_maps.py::test_sources_of_a_shared_type_disagree_without_a_shared_type_mapping`, `tests/test_served_declaration.py::test_the_served_declaration_carries_the_declared_edges`.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R002` | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R002` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R002` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R003` | a source id field absent from its map fails the first test | n/a: the declaration is static data | n/a: no shared state | n/a: all sources declare at load | n/a: the declaration is read-only | n/a: no network | n/a: no data crosses a boundary | a source added without its own map fails the first test |
| `CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R004` | n/a: the declaration is authored code | n/a: it needs only the SDK | n/a: read once at start | n/a: built whole | n/a: deterministic | n/a: bounded | n/a: it gates certification only | n/a: older SDKs never import the module |
