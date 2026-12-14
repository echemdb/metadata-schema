"""Tests for the components -> parts migration step.

Covers the transform directly (cell and electrolyte container, single
electrolyte and the list of electrolytes, idempotency, conflicts) and end-to-end
through the engine against the current JSON schema using the fixture under
``tests/migrations/``.
"""

# ********************************************************************
#  This file is part of mdstools.
#
#        Copyright (C) 2026 Albert Engstfeld
#
#  mdstools is free software: you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation, either version 3 of the License, or
#  (at your option) any later version.
#
#  mdstools is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with mdstools. If not, see <https://www.gnu.org/licenses/>.
# ********************************************************************

import pytest
import yaml
from packaging.version import Version

from mdstools.schema.migrate import MetadataMigrator
from mdstools.schema.migrations import (
    MIGRATIONS,
    UNRELEASED,
    Migration,
    _components_to_parts,
)
from mdstools.schema.validator import validate_metadata

FIXTURE = "tests/migrations/minimum_echemdb_cell_components.yaml"
SCHEMA = "schemas/minimum_echemdb.json"

OLD_CELL = [
    {
        "name": "cell body",
        "part": "vessel",
        "description": "Kel-F hanging meniscus cell body.",
        "comment": "Material from the text.",
    },
    {"name": "glass", "part": "cell"},
]
NEW_CELL = [
    {
        "name": "cell body",
        "type": "vessel",
        "description": "Kel-F hanging meniscus cell body.",
        "comment": "Material from the text.",
    },
    {"name": "glass", "type": "cell"},
]
OLD_CONTAINER = {
    "description": "Glass flask.",
    "components": [{"name": "borosilicate glass", "type": "flask"}],
}
NEW_CONTAINER = {
    "description": "Glass flask.",
    "parts": [{"name": "borosilicate glass", "type": "flask"}],
}


def test_registry_registers_step():
    """The step is registered once, unreleased or stamped to a version > 0.9.1."""
    steps = [m for m in MIGRATIONS if m.apply is _components_to_parts]
    assert len(steps) == 1
    to_version = steps[0].to_version
    assert to_version == UNRELEASED or Version(to_version) > Version("0.9.1")


def test_transform_converts_cell_components():
    """Cell components become parts; ``part`` becomes ``type``."""
    after = _components_to_parts(
        {"system": {"electrochemicalCell": {"type": "H-cell", "components": OLD_CELL}}}
    )
    assert after["system"]["electrochemicalCell"] == {
        "type": "H-cell",
        "parts": NEW_CELL,
    }


def test_transform_converts_container_of_single_electrolyte():
    """The container components of ``system.electrolyte`` become parts."""
    after = _components_to_parts(
        {"system": {"electrolyte": {"electrolyteContainer": OLD_CONTAINER}}}
    )
    assert after["system"]["electrolyte"]["electrolyteContainer"] == NEW_CONTAINER


def test_transform_converts_container_of_electrolyte_list():
    """The container components of each entry of ``system.electrolytes`` become parts."""
    after = _components_to_parts(
        {
            "system": {
                "electrolytes": [
                    {"name": "catholyte", "electrolyteContainer": OLD_CONTAINER},
                    {"name": "anolyte"},
                ]
            }
        }
    )
    electrolytes = after["system"]["electrolytes"]
    assert electrolytes[0]["electrolyteContainer"] == NEW_CONTAINER
    assert electrolytes[1] == {"name": "anolyte"}


def test_transform_is_idempotent():
    """Applying the transform twice is a no-op."""
    once = _components_to_parts(
        {
            "system": {
                "electrolyte": {"electrolyteContainer": OLD_CONTAINER},
                "electrochemicalCell": {"components": OLD_CELL},
            }
        }
    )
    assert _components_to_parts(once) == once


def test_transform_noop_without_components():
    """Documents without the old field are returned unchanged."""
    for doc in (
        {},
        {"system": {}},
        {"system": {"electrochemicalCell": {"type": "H-cell"}}},
        {"system": {"electrolyte": {"type": "aqueous"}}},
    ):
        assert _components_to_parts(doc) == doc


def test_transform_drops_empty_components():
    """An empty components list is removed without creating empty parts."""
    for empty in (None, []):
        after = _components_to_parts(
            {"system": {"electrochemicalCell": {"components": empty}}}
        )
        assert after["system"]["electrochemicalCell"] == {}


def test_transform_rejects_components_and_parts():
    """Both the old and the new field present is ambiguous."""
    with pytest.raises(ValueError):
        _components_to_parts(
            {
                "system": {
                    "electrochemicalCell": {"components": OLD_CELL, "parts": NEW_CELL}
                }
            }
        )


def test_transform_does_not_mutate_input():
    """The transform does not mutate its input document."""
    before = {"system": {"electrochemicalCell": {"components": OLD_CELL}}}
    _components_to_parts(before)
    assert before == {"system": {"electrochemicalCell": {"components": OLD_CELL}}}


def test_fixture_fails_current_schema_but_validates_after_migration(monkeypatch):
    """The old-layout fixture fails the current schema but validates once migrated."""
    with open(FIXTURE, encoding="utf-8") as handle:
        data = yaml.safe_load(handle)

    with pytest.raises(ValueError):
        validate_metadata(data, SCHEMA)

    # Register under a concrete version so the engine applies it (UNRELEASED
    # steps are skipped for concrete targets until a release stamps them).
    monkeypatch.setattr(
        "mdstools.schema.migrate.MIGRATIONS",
        [Migration("0.10.0", "parts", _components_to_parts)],
    )
    migrated = MetadataMigrator(data, "0.10.0").migrated()

    system = migrated["system"]
    assert "components" not in system["electrochemicalCell"]
    assert system["electrochemicalCell"]["parts"] == [
        {
            "name": "cell body",
            "type": "vessel",
            "description": "Kel-F hanging meniscus cell body.",
        },
        {"name": "glass", "type": "cell"},
    ]
    assert system["electrolyte"]["electrolyteContainer"] == {
        "description": "Glass flask.",
        "parts": [{"name": "borosilicate glass", "type": "flask"}],
    }
    assert migrated["echemdbSchemaVersion"] == "0.10.0"
    validate_metadata(migrated, SCHEMA)
