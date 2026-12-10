# CONN-WORLD-REFERENCE-MCP-GEODATA — Quickstart

The shortest proof through the served tool is `uv run pytest tests/test_api_geocoding.py::test_the_tool_uses_the_configured_nominatim_fallback`. It calls `geocode_place_search` through an MCP client, and the answer names the source that answered. Candidate mapping is shown by `uv run pytest tests/test_api_geocoding.py::test_photon_search_maps_fields`.

The whole geocoding area runs with `uv run pytest tests/test_api_geocoding.py`.
