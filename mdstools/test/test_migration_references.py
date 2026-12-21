"""Tests for the url -> references migration step.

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

import pytest
import yaml
from packaging.version import Version

from mdstools.schema.migrate import MetadataMigrator
from mdstools.schema.migrations import (
    MIGRATIONS,
    UNRELEASED,
    Migration,
    _url_to_references,
)
from mdstools.schema.validator import validate_metadata

FIXTURE = "tests/migrations/minimum_echemdb_url.yaml"
SCHEMA = "schemas/minimum_echemdb.json"
DOI = "https://doi.org/10.1002/chem.201803418"
PAGE = "https://your-cell-supplier.com/product/h-cell"


def _system(procedure):
    """Return a document with the procedure at every place that allows one."""
    return {
        "system": {
            "electrodes": [
                {"name": "WE", "preparationProcedure": dict(procedure)},
                {"name": "CE"},
            ],
            "electrochemicalCell": {"preparationProcedure": dict(procedure)},
            "electrolyte": {"preparationProcedure": dict(procedure)},
            "electrolytes": [{"preparationProcedure": dict(procedure)}],
        }
    }


def _cell_source(source):
    """Return a document with the given source of the electrochemical cell."""
    return {"system": {"electrochemicalCell": {"source": dict(source)}}}


def test_registry_registers_step():
    """The step is registered once, unreleased or stamped to a version > 0.10.0."""
    steps = [m for m in MIGRATIONS if m.apply is _url_to_references]
    assert len(steps) == 1
    to_version = steps[0].to_version
    assert to_version == UNRELEASED or Version(to_version) > Version("0.10.0")


def test_transform_moves_preparation_urls():
    """Electrodes, cell and electrolytes are all converted."""
    before = _system({"url": DOI})
    assert _url_to_references(before) == _system({"references": [DOI]})
    assert before == _system({"url": DOI})  # input is not mutated


def test_transform_moves_any_url_of_a_preparation_procedure():
    """In a preparation procedure, a URL that is not a DOI moves as well."""
    assert _url_to_references(_system({"url": PAGE})) == _system({"references": [PAGE]})


def test_transform_keeps_other_fields_and_order():
    """Steps and comment carry over and the key keeps its position."""
    procedure = {"steps": ["Polished."], "url": DOI, "comment": "Note."}
    after = _url_to_references(_system(procedure))
    moved = after["system"]["electrodes"][0]["preparationProcedure"]
    assert list(moved.items()) == [
        ("steps", ["Polished."]),
        ("references", [DOI]),
        ("comment", "Note."),
    ]


def test_transform_moves_experimental_url():
    """The url of experimental becomes references."""
    before = {"experimental": {"tags": ["BCV"], "url": DOI}}
    assert _url_to_references(before) == {
        "experimental": {"tags": ["BCV"], "references": [DOI]}
    }


def test_transform_moves_doi_of_cell_source_to_cell():
    """A DOI URL on the source of the cell moves to the references of the cell."""
    before = {
        "system": {"electrochemicalCell": {"type": "H-cell", "source": {"url": DOI}}}
    }
    after = _url_to_references(before)
    assert after == {
        "system": {"electrochemicalCell": {"type": "H-cell", "references": [DOI]}}
    }
    assert before["system"]["electrochemicalCell"]["source"] == {"url": DOI}


def test_transform_keeps_rest_of_cell_source():
    """A source that holds more than the DOI stays, after the references."""
    after = _url_to_references(_cell_source({"url": DOI, "comment": "Note."}))
    cell = after["system"]["electrochemicalCell"]
    assert list(cell.items()) == [
        ("references", [DOI]),
        ("source", {"comment": "Note."}),
    ]


def test_transform_cell_doi_already_listed():
    """A DOI URL already in the references of the cell is dropped."""
    doc = {
        "system": {"electrochemicalCell": {"references": [DOI], "source": {"url": DOI}}}
    }
    assert _url_to_references(doc) == {
        "system": {"electrochemicalCell": {"references": [DOI]}}
    }


def test_transform_raises_on_cell_doi_and_other_references():
    """A cell with other references and a DOI on its source needs manual resolution."""
    doc = {
        "system": {
            "electrochemicalCell": {
                "references": ["https://doi.org/10.1/x"],
                "source": {"url": DOI},
            }
        }
    }
    with pytest.raises(ValueError, match="both url and references"):
        _url_to_references(doc)


def test_transform_keeps_product_page_of_cell_source():
    """Any other URL on the source of the cell stays in url."""
    doc = _cell_source({"url": PAGE})
    assert _url_to_references(doc) == doc


def test_transform_leaves_other_urls():
    """URLs outside of the replaced classes are not moved."""
    doc = {
        "source": {"url": DOI},
        "eln": {"url": PAGE},
        "system": {"electrodes": [{"name": "WE", "source": {"url": PAGE}}]},
    }
    assert _url_to_references(doc) == doc


def test_transform_is_idempotent():
    """Documents without the old field are returned unchanged."""
    for doc in (
        {},
        {"system": {}},
        _system({"references": [DOI]}),
        _system({}),
        {
            "system": {
                "electrochemicalCell": {"references": [DOI], "source": {"url": PAGE}}
            }
        },
        {"experimental": {"references": [DOI]}},
    ):
        assert _url_to_references(doc) == doc


def test_transform_drops_url_already_listed():
    """A url that is already in references is dropped."""
    after = _url_to_references(_system({"url": DOI, "references": [DOI]}))
    assert after == _system({"references": [DOI]})


def test_transform_raises_on_both_fields():
    """A url next to references that do not list it needs manual resolution."""
    with pytest.raises(ValueError, match="both url and references"):
        _url_to_references(
            {"experimental": {"url": DOI, "references": ["https://doi.org/10.1/x"]}}
        )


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
        [Migration("0.11.0", "references", _url_to_references)],
    )
    migrated = MetadataMigrator(data, "0.11.0").migrated()

    system = migrated["system"]
    for procedure in (
        system["electrodes"][1]["preparationProcedure"],
        system["electrolyte"]["preparationProcedure"],
    ):
        assert "url" not in procedure
        assert procedure["references"]
    assert system["electrochemicalCell"]["references"] == [DOI]
    assert "source" not in system["electrochemicalCell"]
    assert migrated["experimental"]["references"] == [DOI]
    assert migrated["source"]["url"] == DOI
    assert migrated["echemdbSchemaVersion"] == "0.11.0"
    validate_metadata(migrated, SCHEMA)
