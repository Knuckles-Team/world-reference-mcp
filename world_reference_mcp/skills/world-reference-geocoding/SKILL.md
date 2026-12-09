---
name: world-reference-geocoding
skill_type: skill
description: >-
  Resolve place names to stable place references via the world-reference-mcp MCP server — search places (`geocode_place_search`) through the keyless Photon geocoder with the operator-selected Nominatim fallback. Use when the agent must turn a place name into coordinates and one OpenStreetMap identity (`place_ref`) for world queries, hazard cards or event places.
license: MIT
tags: [world-reference, geocoding, places, photon, nominatim, mcp]
metadata:
  author: Knuckles-Team
  version: '0.1.0'
---

# World Reference Geocoding

Scope: Resolve place names to stable place references via the
world-reference-mcp MCP server — search places (`geocode_place_search`)
through the keyless Photon geocoder with the operator-selected Nominatim
fallback. Use when the agent must turn a place name into coordinates and one
OpenStreetMap identity (`place_ref`) for world queries, hazard cards or event
places. Do NOT use to resolve a name to a taxon id (use
`world-reference-taxonomy`) or to align an identifier to Wikidata (use
`world-reference-alignment`).

Place search against **Photon (komoot)** — the keyless primary — with the
operator-selected **Nominatim** endpoint as the bounded fallback (unset
disables it; the public instance is never a silent default).

## When to use

- Turn a place name into coordinates and a stable `place_ref` identity.
- Give a world query, hazard card or event place its place reference.
- Read the same place from either source: one `place_ref`, one identity.

## How

1. Call `geocode_place_search` with the place name (`query`) and a result
   count (`limit`, 1..100).
2. Read the answer's `source` — the source that answered — and each
   candidate's `place_ref`, `name`, `kind`, `latitude`, `longitude`,
   `country`, `countrycode`.
3. A candidate's `countrycode` aligns to its Wikidata country item through
   the existing `wikidata_alignment_search` stream (entity type `country`).

## Rules

- Never invent a place the sources do not report; an empty answer is the
  answer, with its source named.
- The same place keeps one identity: `place_ref` is the OpenStreetMap
  identity space (`osm:<type>/<id>`), shared by both sources.
- Places, never people: the surface models places and the coordinates of
  assets' locations — no candidate names a natural person as its subject.
