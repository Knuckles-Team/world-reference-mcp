# World Reference

[Pages](https://knuckles-team.github.io/world-reference-mcp/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=world-reference-mcp) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/world-reference-mcp)](https://pypi.org/project/world-reference-mcp/) [![License](https://img.shields.io/pypi/l/world-reference-mcp)](LICENSE) [![CI](https://github.com/Knuckles-Team/world-reference-mcp/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/world-reference-mcp/actions/workflows/connector.yml)

Look up public reference data: species and taxonomy, ontology terms, food nutrition, wildlife sightings, weather history and places.

## What you can ask

- What is the taxonomic classification of the snow leopard?
- How much protein and iron are in a cup of cooked lentils?
- What was the daily weather in Lisbon for the first week of March?

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="World Reference tools")`. Arbora serves this connector as the fleet server `world-reference-mcp`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `world-reference-mcp`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install world-reference-mcp
world-reference-mcp --transport stdio
```

## Example

Returns matching places with their coordinates; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "world-reference-mcp",
        "tool": "geocode_place_search",
        "arguments": {"query": "Lisbon"},
    },
)
```

## Tools by purpose

10 tools; 10 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Taxonomy | Search the NCBI Taxonomy and the GBIF backbone for organisms by name. | none |
| Ontology terms | List the terms of an OBO ontology and find Wikidata items aligned to an external id. | none |
| Food and nutrition | Search USDA FoodData Central, with the nutrient amounts of each food. | none |
| Species observations | Search GBIF occurrence records and iNaturalist community observations. | none |
| Weather history | Fetch daily historical weather for a place or for a NOAA station. | none |
| Places | Search places by name and get their coordinates. | none |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `WORLD_REFERENCE_CONTACT_EMAIL` | no | Contact email sent to public data providers that ask who is calling. |
| `WORLD_REFERENCE_USER_AGENT` | no | User agent sent to the public data providers. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
