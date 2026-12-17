"""What World Reference provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence="Look up public reference data: species and taxonomy, ontology terms, food nutrition, wildlife sightings, weather history and places.",
    asks=(
        "What is the taxonomic classification of the snow leopard?",
        "How much protein and iron are in a cup of cooked lentils?",
        "What was the daily weather in Lisbon for the first week of March?",
    ),
    example=ProfileExample(
        tool="geocode_place_search",
        arguments={"query": "Lisbon"},
        text="Returns matching places with their coordinates; nothing is changed.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Taxonomy",
            can_do="Search the NCBI Taxonomy and the GBIF backbone for organisms by name.",
            tools=("taxonomy_*",),
        ),
        ProfilePurpose(
            purpose="Ontology terms",
            can_do="List the terms of an OBO ontology and find Wikidata items aligned to an external id.",
            tools=("reference_term_list", "wikidata_alignment_search"),
        ),
        ProfilePurpose(
            purpose="Food and nutrition",
            can_do="Search USDA FoodData Central, with the nutrient amounts of each food.",
            tools=("fdc_food_search",),
        ),
        ProfilePurpose(
            purpose="Species observations",
            can_do="Search GBIF occurrence records and iNaturalist community observations.",
            tools=("gbif_occurrence_search", "inaturalist_observation_search"),
        ),
        ProfilePurpose(
            purpose="Weather history",
            can_do="Fetch daily historical weather for a place or for a NOAA station.",
            tools=("open_meteo_weather_observation", "noaa_ghcnd_daily"),
        ),
        ProfilePurpose(
            purpose="Places",
            can_do="Search places by name and get their coordinates.",
            tools=("geocode_place_search",),
        ),
    ),
    settings=(
        ProfileSetting(
            name="WORLD_REFERENCE_CONTACT_EMAIL",
            required=False,
            meaning="Contact email sent to public data providers that ask who is calling.",
            example="you@example.com",
        ),
        ProfileSetting(
            name="WORLD_REFERENCE_USER_AGENT",
            required=False,
            meaning="User agent sent to the public data providers.",
        ),
    ),
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    profile=PROFILE,
    title="World Reference",
)
