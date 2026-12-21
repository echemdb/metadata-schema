"""Tests for the refinement -> preparationProcedure migration step.

Covers the transform directly and end-to-end through the engine against the
current JSON schema using the fixture under ``tests/migrations/``.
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

from copy import deepcopy

import pytest
import yaml
from packaging.version import Version

from mdstools.schema.migrate import MetadataMigrator
from mdstools.schema.migrations import (
    MIGRATIONS,
    UNRELEASED,
    Migration,
    _refinement_to_preparation_procedure,
)
from mdstools.schema.validator import validate_metadata

FIXTURE = "tests/migrations/minimum_echemdb_component_refinement.yaml"
SCHEMA = "schemas/minimum_echemdb.json"


def _system(material):
    """Return a document with the material at every place that allows one."""
    return {
        "system": {
            "electrolyte": {"components": [deepcopy(material)]},
            "electrolytes": [{"components": [deepcopy(material)]}],
            "atmosphere": {"components": [deepcopy(material)]},
            "electrodes": [deepcopy(material)],
        }
    }


def test_registry_registers_step():
    """The step is registered once, unreleased or stamped to a version > 0.11.0."""
    steps = [m for m in MIGRATIONS if m.apply is _refinement_to_preparation_procedure]
    assert len(steps) == 1
    to_version = steps[0].to_version
    assert to_version == UNRELEASED or Version(to_version) > Version("0.11.0")


def test_transform_moves_refinements_everywhere():
    """Components of all electrolytes and the atmosphere, and electrodes."""
    before = _system({"name": "X", "purity": {"refinement": "Dried.", "value": 99}})
    after = _refinement_to_preparation_procedure(before)
    assert after == _system(
        {
            "name": "X",
            "preparationProcedure": {"steps": ["Dried."]},
            "purity": {"value": 99},
        }
    )
    assert before == _system(
        {"name": "X", "purity": {"refinement": "Dried.", "value": 99}}
    )  # input is not mutated


def test_transform_collects_all_refinements_in_order():
    """source, source.purity and purity give one step each, after the source."""
    material = {
        "name": "X",
        "source": {
            "supplier": "Merck",
            "refinement": "Distilled.",
            "purity": {"refinement": "Filtered.", "grade": "p.a."},
        },
        "purity": {"refinement": "Dried.", "value": 99},
    }
    after = _refinement_to_preparation_procedure(_system(material))
    migrated = after["system"]["electrolyte"]["components"][0]
    assert list(migrated.items()) == [
        ("name", "X"),
        ("source", {"supplier": "Merck", "purity": {"grade": "p.a."}}),
        ("preparationProcedure", {"steps": ["Distilled.", "Filtered.", "Dried."]}),
        ("purity", {"value": 99}),
    ]


def test_transform_appends_to_existing_steps():
    """Steps are appended to an existing procedure, without duplicates."""
    material = {
        "name": "WE",
        "preparationProcedure": {"steps": ["Flame annealed."], "comment": "Note."},
        "purity": {"refinement": "Sputtered.  "},
        "source": {"refinement": "Flame annealed."},
    }
    after = _refinement_to_preparation_procedure({"system": {"electrodes": [material]}})
    assert after["system"]["electrodes"][0] == {
        "name": "WE",
        "preparationProcedure": {
            "steps": ["Flame annealed.", "Sputtered."],
            "comment": "Note.",
        },
    }


def test_transform_removes_empty_refinement():
    """An empty refinement gives no step; an emptied source is removed."""
    after = _refinement_to_preparation_procedure(
        _system({"name": "X", "source": {"refinement": " "}})
    )
    assert after == _system({"name": "X"})


def test_transform_quality_to_grade():
    """With a supplier, a quality takes the place of source.purity.grade."""
    after = _refinement_to_preparation_procedure(
        _system({"name": "X", "source": {"quality": "p.a.", "supplier": "Merck"}})
    )
    migrated = after["system"]["electrolyte"]["components"][0]
    assert list(migrated["source"].items()) == [
        ("purity", {"grade": "p.a."}),
        ("supplier", "Merck"),
    ]


@pytest.mark.parametrize("key", ["supplier", "manufacturer"])
def test_transform_supplied_quality_stays_in_source(key):
    """A manufacturer is enough to keep the grade as supplied in the source."""
    after = _refinement_to_preparation_procedure(
        _system({"name": "X", "source": {key: "Wako", "quality": "Superior"}})
    )
    assert after == _system(
        {"name": "X", "source": {key: "Wako", "purity": {"grade": "Superior"}}}
    )


def test_transform_quality_fills_missing_grade():
    """A quality fills an empty grade of an existing source.purity."""
    after = _refinement_to_preparation_procedure(
        _system(
            {
                "name": "X",
                "source": {
                    "supplier": "Merck",
                    "quality": "p.a.",
                    "purity": {"value": 99},
                },
            }
        )
    )
    assert after == _system(
        {
            "name": "X",
            "source": {"supplier": "Merck", "purity": {"grade": "p.a.", "value": 99}},
        }
    )


@pytest.mark.parametrize(
    "source, expected",
    [
        (
            {"supplier": "Merck", "quality": "p.a.", "purity": {"grade": "p.a."}},
            {"supplier": "Merck", "purity": {"grade": "p.a."}},
        ),
        (
            {"supplier": "Merck", "quality": "p.a.", "purity": {"grade": "Suprapur"}},
            {
                "supplier": "Merck",
                "purity": {"grade": "Suprapur"},
                "comment": "Quality: p.a.",
            },
        ),
        (
            {
                "supplier": "Merck",
                "comment": "Note.",
                "quality": "p.a.",
                "purity": {"grade": "Suprapur"},
            },
            {
                "supplier": "Merck",
                "comment": "Note. Quality: p.a.",
                "purity": {"grade": "Suprapur"},
            },
        ),
    ],
)
def test_transform_quality_next_to_grade(source, expected):
    """A quality equal to the grade is dropped, another one goes to the comment."""
    after = _refinement_to_preparation_procedure(
        _system({"name": "X", "source": source})
    )
    assert after == _system({"name": "X", "source": expected})


def _component(material):
    """Return the migrated first component of the electrolyte."""
    after = _refinement_to_preparation_procedure(_system(material))
    return after["system"]["electrolyte"]["components"][0]


def test_transform_lab_quality_with_refinement():
    """Without supplier the quality is the purity after the preparation."""
    migrated = _component(
        {
            "name": "H2O",
            "source": {"quality": "ultrapure water", "refinement": "Millipore Milli-Q"},
            "type": "solvent",
        }
    )
    assert list(migrated.items()) == [
        ("name", "H2O"),
        ("preparationProcedure", {"steps": ["Millipore Milli-Q"]}),
        ("purity", {"grade": "ultrapure water"}),
        ("type", "solvent"),
    ]


def test_transform_lab_quality_without_refinement():
    """A new purity takes the place of the removed source."""
    migrated = _component(
        {"name": "H2O", "source": {"quality": "ultrapure water"}, "type": "solvent"}
    )
    assert list(migrated.items()) == [
        ("name", "H2O"),
        ("purity", {"grade": "ultrapure water"}),
        ("type", "solvent"),
    ]


def test_transform_lab_quality_after_kept_source():
    """A source that keeps other fields stays, the new purity follows it."""
    migrated = _component(
        {"name": "H2O", "source": {"quality": "ultrapure water", "lot": "1"}}
    )
    assert list(migrated.items()) == [
        ("name", "H2O"),
        ("source", {"lot": "1"}),
        ("purity", {"grade": "ultrapure water"}),
    ]


def test_transform_lab_quality_into_existing_purity():
    """The quality becomes the first key of an existing purity without grade."""
    toc = {"value": 3, "unit": "ppb"}
    migrated = _component(
        {
            "name": "H2O",
            "source": {"quality": "ultrapure water", "refinement": "Milli-Q"},
            "purity": {"totalOrganicCarbon": toc},
        }
    )
    assert list(migrated.items()) == [
        ("name", "H2O"),
        ("preparationProcedure", {"steps": ["Milli-Q"]}),
        ("purity", {"grade": "ultrapure water", "totalOrganicCarbon": toc}),
    ]
    assert list(migrated["purity"]) == ["grade", "totalOrganicCarbon"]


def test_transform_lab_quality_conflicting_grade():
    """A different grade is kept, the quality goes to the comment of the material."""
    migrated = _component(
        {
            "name": "H2O",
            "comment": "Note.",
            "source": {"quality": "ultrapure water"},
            "purity": {"grade": "Type I"},
        }
    )
    assert migrated == {
        "name": "H2O",
        "comment": "Note. Quality: ultrapure water",
        "purity": {"grade": "Type I"},
    }


@pytest.mark.parametrize(
    "refinement",
    ["as-received", "As received", "used as received.", " Used as received. "],
)
def test_transform_drops_as_received(refinement):
    """A refinement that says nothing was done gives no step."""
    migrated = _component(
        {"name": "X", "source": {"supplier": "Merck", "refinement": refinement}}
    )
    assert migrated == {"name": "X", "source": {"supplier": "Merck"}}


def test_transform_lab_quality_is_idempotent():
    """Migrating a migrated lab-made component again changes nothing."""
    before = _system(
        {
            "name": "H2O",
            "source": {"quality": "ultrapure water", "refinement": "Milli-Q"},
        }
    )
    after = _refinement_to_preparation_procedure(before)
    assert _refinement_to_preparation_procedure(after) == after


def test_transform_is_idempotent():
    """Documents without the old fields are returned unchanged."""
    for doc in (
        {},
        {"system": {}},
        _system({"name": "X"}),
        _system(
            {
                "name": "X",
                "source": {"purity": {"grade": "p.a."}},
                "preparationProcedure": {"steps": ["Dried."]},
                "purity": {"value": 99},
            }
        ),
    ):
        assert _refinement_to_preparation_procedure(doc) == doc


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
        [Migration("0.12.0", "refinement", _refinement_to_preparation_procedure)],
    )
    migrated = MetadataMigrator(data, "0.12.0").migrated()

    water, salt = migrated["system"]["electrolyte"]["components"]
    assert "source" not in water
    assert water["preparationProcedure"] == {"steps": ["Sartorius Arium 611UV"]}
    assert water["purity"] == {"grade": "ultrapure water"}
    assert salt["source"] == {
        "supplier": "Merck",
        "purity": {"grade": "Suprapur"},
        "comment": "Quality: p.a.",
    }
    assert salt["preparationProcedure"] == {"steps": ["Dried at 120 °C."]}
    assert salt["purity"] == {"value": 99.99, "unit": "pct"}

    electrode = migrated["system"]["electrodes"][1]
    assert electrode["preparationProcedure"]["steps"] == [
        "Flame annealed.",
        "Sputtered and annealed in UHV.",
    ]
    assert "refinement" not in electrode["purity"]
    assert migrated["echemdbSchemaVersion"] == "0.12.0"
    validate_metadata(migrated, SCHEMA)
