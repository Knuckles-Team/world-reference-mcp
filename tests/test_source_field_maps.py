"""Sources that share a record type each keep their own field map (CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R003)."""

from __future__ import annotations

from collections import defaultdict

import pytest
from scion_sdk.ingest import load_declaration


def _by_type() -> dict[str, list[str]]:
    declaration = load_declaration("world_reference_mcp")
    grouped: dict[str, list[str]] = defaultdict(list)
    for source in declaration.sources:
        grouped[source.record_type].append(source.source_id)
    return grouped


@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R003")
def test_every_source_declares_its_own_field_map_on_its_id_field() -> None:
    declaration = load_declaration("world_reference_mcp")
    assert {s.source_id for s in declaration.sources} == set(
        declaration.source_mappings
    )
    for source in declaration.sources:
        mapping = declaration.source_mappings[source.source_id]
        assert mapping.fields[source.id_field] == source.id_field


@pytest.mark.spec("CONN-WORLD-REFERENCE-MCP-CONNECTOR-CONTENT-R003")
def test_sources_of_a_shared_type_disagree_without_a_shared_type_mapping() -> None:
    declaration = load_declaration("world_reference_mcp")
    shared = {t: ids for t, ids in _by_type().items() if len(ids) > 1}
    assert set(shared) == {"organism_observation", "taxon", "weather_observation"}
    for record_type, ids in shared.items():
        maps = {tuple(declaration.source_mappings[i].fields) for i in ids}
        assert len(maps) == len(ids), record_type
        assert record_type not in declaration.schema_mappings
