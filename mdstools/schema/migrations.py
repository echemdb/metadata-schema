"""Registry of metadata schema migrations.

Each :class:`Migration` upgrades a metadata dict across one *breaking* schema
release. Only breaking changes (minor-version bumps) need an entry — additive
changes are backward-compatible and require none.

A step for an upcoming breaking change uses the :data:`UNRELEASED` placeholder
as its target version; the concrete version is stamped in when the release is
cut (see the ``finalize_migrations`` release helper). Released steps keep their
concrete target version permanently as the migration history grows.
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

import re
from copy import deepcopy
from dataclasses import dataclass
from typing import Callable

#: Placeholder target used while a breaking change has not been released yet.
#: It is rewritten to the concrete release version when a tag is cut (see the
#: ``finalize_migrations`` release helper, added in a later stage).
UNRELEASED = "UNRELEASED"


@dataclass(frozen=True)
class Migration:
    """A single breaking-change upgrade step.

    :param to_version: The schema version this step produces (a breaking
        release), or :data:`UNRELEASED` while it has not been released yet.
    :param description: Human-readable summary of the change.
    :param apply: A pure ``dict -> dict`` transform that upgrades a metadata
        document. It must not mutate its input and should be idempotent
        (applying it to already-migrated data is a no-op).

    EXAMPLES::

        >>> from mdstools.schema.migrations import Migration
        >>> step = Migration("0.8.0", "example", lambda data: data)
        >>> step.to_version
        '0.8.0'

    """

    to_version: str
    description: str
    apply: Callable[[dict], dict]


def _move_temperature_to_operation_parameters(data: dict) -> dict:
    r"""Breaking change for 0.8.0: relocate the electrolyte temperature.

    Move ``system.electrolyte.temperature`` to
    ``experimental.operationParameters.temperature``. The old value is a
    ``Quantity`` and the new slot is a ``ControlledQuantity`` (a superset), so
    the value carries over unchanged.

    Pure ``dict -> dict``: the input is not mutated. Idempotent — if there is no
    ``temperature`` under ``system.electrolyte`` (already migrated, or never
    present) the document is returned unchanged.

    :raises ValueError: if ``temperature`` is present in *both* the old and new
        locations with different values (ambiguous — needs manual resolution).

    EXAMPLES::

        >>> from mdstools.schema.migrations import (
        ...     _move_temperature_to_operation_parameters as move)
        >>> before = {"system": {"electrolyte": {"temperature": {"value": 298}}}}
        >>> after = move(before)
        >>> after["experimental"]["operationParameters"]["temperature"]
        {'value': 298}
        >>> "temperature" in after["system"]["electrolyte"]
        False
        >>> move(after) == after      # idempotent
        True

    """
    result = deepcopy(data)

    electrolyte = result.get("system", {}).get("electrolyte", {})
    if not isinstance(electrolyte, dict) or "temperature" not in electrolyte:
        return result
    temperature = electrolyte.pop("temperature")

    experimental = result.setdefault("experimental", {})
    operation = experimental.setdefault("operationParameters", {})
    existing = operation.get("temperature")
    if existing is not None and existing != temperature:
        raise ValueError(
            "cannot migrate temperature: it is present under both "
            "system.electrolyte and experimental.operationParameters with "
            "different values; resolve this manually before migrating."
        )
    operation.setdefault("temperature", temperature)
    return result


def _cleaning_procedure_to_preparation_procedure(data: dict) -> dict:
    r"""Breaking change: replace the cell's ``cleaningProcedure`` string.

    Move ``system.electrochemicalCell.cleaningProcedure`` (a free-text string)
    into ``system.electrochemicalCell.preparationProcedure.description`` (a
    list of steps), following the shared ``PreparationProcedure`` structure
    already used by electrodes. If a ``preparationProcedure.description`` exists
    already, the cleaning text is appended to it (unless already listed), so no
    information is lost.

    Pure ``dict -> dict``: the input is not mutated. Idempotent: if there is no
    ``cleaningProcedure`` (already migrated, or never present) the document is
    returned unchanged.

    EXAMPLES::

        >>> from mdstools.schema.migrations import (
        ...     _cleaning_procedure_to_preparation_procedure as move)
        >>> before = {"system": {"electrochemicalCell": {
        ...     "cleaningProcedure": "Boiled in Milli-Q water."}}}
        >>> after = move(before)
        >>> after["system"]["electrochemicalCell"]
        {'preparationProcedure': {'description': ['Boiled in Milli-Q water.']}}
        >>> move(after) == after      # idempotent
        True

    An existing preparation procedure is extended rather than overwritten::

        >>> both = {"system": {"electrochemicalCell": {
        ...     "cleaningProcedure": "Boiled.",
        ...     "preparationProcedure": {"url": "https://doi.org/x",
        ...                              "description": ["Assembled."]}}}}
        >>> move(both)["system"]["electrochemicalCell"]["preparationProcedure"]
        {'url': 'https://doi.org/x', 'description': ['Assembled.', 'Boiled.']}

    """
    result = deepcopy(data)

    system = result.get("system")
    cell = system.get("electrochemicalCell") if isinstance(system, dict) else None
    if not isinstance(cell, dict) or "cleaningProcedure" not in cell:
        return result
    cleaning = cell.pop("cleaningProcedure")

    if cleaning is None or cleaning == "" or cleaning == []:
        return result
    steps = list(cleaning) if isinstance(cleaning, list) else [str(cleaning)]

    preparation = cell.get("preparationProcedure")
    if preparation is None:
        preparation = cell["preparationProcedure"] = {}
    description = preparation.get("description")
    if description is None:
        description = []
    elif not isinstance(description, list):
        description = [description]
    description.extend(step for step in steps if step not in description)
    preparation["description"] = description
    return result


def _components_to_parts(data: dict) -> dict:
    r"""Breaking change: group cell and container components into parts.

    Convert the flat ``system.electrochemicalCell.components`` list
    (``name``, ``part``, ``description``, ``comment``) into
    ``system.electrochemicalCell.parts``: ``name``, ``description`` and
    ``comment`` carry over, ``part`` becomes the generic ``type`` of the part.

    Convert ``electrolyteContainer.components`` (``name``, ``type``,
    ``comment``) of the electrolyte into ``electrolyteContainer.parts`` with
    the same fields. Both ``system.electrolyte`` and the list
    ``system.electrolytes`` are handled.

    The conversion is structural: no ``components`` (materials) are created
    for the new parts, since the old layout has no field for the material.

    Pure ``dict -> dict``: the input is not mutated. Idempotent: documents
    without the old ``components`` are returned unchanged.

    :raises ValueError: if ``components`` and ``parts`` are both present
        (ambiguous; needs manual resolution).

    EXAMPLES::

        >>> from mdstools.schema.migrations import _components_to_parts as move
        >>> before = {"system": {"electrochemicalCell": {"components": [
        ...     {"name": "cell body", "part": "vessel", "description": "Glass."}]}}}
        >>> after = move(before)
        >>> after["system"]["electrochemicalCell"]
        {'parts': [{'name': 'cell body', 'type': 'vessel', 'description': 'Glass.'}]}
        >>> move(after) == after      # idempotent
        True

    The container of the electrolyte keeps its fields::

        >>> container = {"system": {"electrolyte": {"electrolyteContainer": {
        ...     "description": "Glass flask.",
        ...     "components": [{"name": "borosilicate glass", "type": "flask"}]}}}}
        >>> move(container)["system"]["electrolyte"]["electrolyteContainer"]
        {'description': 'Glass flask.', 'parts': [{'name': 'borosilicate glass', 'type': 'flask'}]}

    """
    result = deepcopy(data)

    system = result.get("system")
    if not isinstance(system, dict):
        return result

    def convert(owner, where, rename):
        if not isinstance(owner, dict) or "components" not in owner:
            return
        components = owner.pop("components")
        if "parts" in owner:
            raise ValueError(
                f"cannot migrate {where}: it has both components and parts; "
                "resolve this manually before migrating."
            )
        if not components:
            return
        owner["parts"] = [
            {rename.get(key, key): value for key, value in component.items()}
            for component in components
        ]

    convert(
        system.get("electrochemicalCell"),
        "system.electrochemicalCell",
        {"part": "type"},
    )

    electrolytes = [system.get("electrolyte")]
    if isinstance(system.get("electrolytes"), list):
        electrolytes.extend(system["electrolytes"])
    for electrolyte in electrolytes:
        if isinstance(electrolyte, dict):
            convert(
                electrolyte.get("electrolyteContainer"),
                "the electrolyteContainer of an electrolyte",
                {},
            )
    return result


def _preparation_description_to_steps(data: dict) -> dict:
    r"""Breaking change: rename ``preparationProcedure.description`` to ``steps``.

    The field is a list with one item per step, unlike every other
    ``description`` of the schema, which is a single text. The preparation
    procedures of the electrodes, the electrochemical cell and the electrolyte
    (``system.electrolyte`` and the list ``system.electrolytes``) are handled.
    A single string becomes a list with one step.

    Pure ``dict -> dict``: the input is not mutated. Idempotent: procedures
    without a ``description`` are returned unchanged.

    :raises ValueError: if a procedure has both ``description`` and ``steps``
        (ambiguous; needs manual resolution).

    EXAMPLES::

        >>> from mdstools.schema.migrations import (
        ...     _preparation_description_to_steps as rename)
        >>> before = {"system": {"electrodes": [{"name": "WE",
        ...     "preparationProcedure": {"description": ["Polished.", "Rinsed."]}}]}}
        >>> after = rename(before)
        >>> after["system"]["electrodes"][0]["preparationProcedure"]
        {'steps': ['Polished.', 'Rinsed.']}
        >>> rename(after) == after      # idempotent
        True

    """
    result = deepcopy(data)

    system = result.get("system")
    if not isinstance(system, dict):
        return result

    owners = [system.get("electrochemicalCell"), system.get("electrolyte")]
    for key in ("electrodes", "electrolytes"):
        if isinstance(system.get(key), list):
            owners.extend(system[key])

    for owner in owners:
        procedure = (
            owner.get("preparationProcedure") if isinstance(owner, dict) else None
        )
        if not isinstance(procedure, dict) or "description" not in procedure:
            continue
        if "steps" in procedure:
            raise ValueError(
                "cannot migrate a preparationProcedure that has both description "
                "and steps; resolve this manually before migrating."
            )
        steps = procedure["description"]
        if isinstance(steps, str):
            steps = [steps]
        # Rebuild the mapping to keep the position of the renamed key.
        items = [
            ("steps", steps) if key == "description" else (key, value)
            for key, value in procedure.items()
        ]
        procedure.clear()
        procedure.update(items)
    return result


def _is_doi_url(url) -> bool:
    r"""Return whether ``url`` is a DOI URL, i.e., points to ``doi.org``.

    EXAMPLES::

        >>> from mdstools.schema.migrations import _is_doi_url
        >>> _is_doi_url("https://doi.org/10.1002/chem.201803418")
        True
        >>> _is_doi_url("http://dx.doi.org/10.1002/chem.201803418")
        True
        >>> _is_doi_url("https://your-cell-supplier.com/product/h-cell")
        False

    """
    return (
        isinstance(url, str)
        and re.match(r"^https?://(dx\.)?doi\.org/", url) is not None
    )


def _url_to_references(data: dict) -> dict:
    r"""Breaking change: replace ``url`` by the list ``references``.

    In the preparation procedures (of the electrodes, the electrochemical cell
    and the electrolyte, ``system.electrolyte`` and the list
    ``system.electrolytes``) and in ``experimental``, ``url: X`` becomes
    ``references: [X]`` at the position of ``url``.

    The source of the electrochemical cell keeps ``url`` for the product page
    of a commercial cell. A DOI URL in
    ``system.electrochemicalCell.source.url`` moves to
    ``system.electrochemicalCell.references``, at the position of ``source``;
    a ``source`` left empty is removed. Any other URL stays in ``source.url``.

    Pure ``dict -> dict``: the input is not mutated. Idempotent: objects
    without the old ``url`` are returned unchanged.

    :raises ValueError: if an object has both ``url`` and ``references`` and
        the URL is not already listed (ambiguous; needs manual resolution).

    EXAMPLES:

    A preparation procedure and the experimental section::

        >>> from mdstools.schema.migrations import _url_to_references as move
        >>> before = {"system": {"electrodes": [{"name": "WE",
        ...     "preparationProcedure": {"steps": ["Polished."],
        ...                              "url": "https://doi.org/10.1/a"}}]},
        ...     "experimental": {"tags": ["BCV"], "url": "https://doi.org/10.1/b"}}
        >>> after = move(before)
        >>> after["system"]["electrodes"][0]["preparationProcedure"]
        {'steps': ['Polished.'], 'references': ['https://doi.org/10.1/a']}
        >>> after["experimental"]
        {'tags': ['BCV'], 'references': ['https://doi.org/10.1/b']}
        >>> move(after) == after      # idempotent
        True

    A DOI URL on the source of the cell moves to the references of the cell::

        >>> doi = {"system": {"electrochemicalCell": {"type": "H-cell", "source": {
        ...     "url": "https://doi.org/10.1002/chem.201803418"}}}}
        >>> move(doi)["system"]["electrochemicalCell"]
        {'type': 'H-cell', 'references': ['https://doi.org/10.1002/chem.201803418']}

    The product page of a commercial cell stays in ``url``::

        >>> page = {"system": {"electrochemicalCell": {"source": {
        ...     "url": "https://your-cell-supplier.com/product/h-cell"}}}}
        >>> move(page) == page
        True

    """
    result = deepcopy(data)

    def convert(owner, where):
        if not isinstance(owner, dict) or "url" not in owner:
            return
        url = owner["url"]
        references = owner.get("references")
        if references is not None:
            if url in references:
                del owner["url"]
                return
            raise ValueError(
                f"cannot migrate {where}: it has both url and references; "
                "resolve this manually before migrating."
            )
        # Rebuild the mapping to keep the position of the renamed key.
        items = [
            ("references", [url]) if key == "url" else (key, value)
            for key, value in owner.items()
        ]
        owner.clear()
        owner.update(items)

    system = result.get("system")
    if isinstance(system, dict):
        owners = [system.get("electrochemicalCell"), system.get("electrolyte")]
        for key in ("electrodes", "electrolytes"):
            if isinstance(system.get(key), list):
                owners.extend(system[key])
        for owner in owners:
            if isinstance(owner, dict):
                convert(owner.get("preparationProcedure"), "a preparationProcedure")

        _cell_source_doi_to_references(system.get("electrochemicalCell"))

    convert(result.get("experimental"), "experimental")
    return result


def _cell_source_doi_to_references(cell) -> None:
    r"""Move a DOI URL of the cell's ``source`` to the cell's ``references``.

    Helper of :func:`_url_to_references`; changes ``cell`` in place. The
    ``references`` take the position of ``source``, and a ``source`` left
    empty is removed.

    :raises ValueError: if the cell has ``references`` that do not list the
        DOI URL (ambiguous; needs manual resolution).

    EXAMPLES::

        >>> from mdstools.schema.migrations import (
        ...     _cell_source_doi_to_references as move)
        >>> cell = {"source": {"url": "https://doi.org/10.1/a", "comment": "Note."},
        ...         "comment": "Cell."}
        >>> move(cell)
        >>> cell
        {'references': ['https://doi.org/10.1/a'], 'source': {'comment': 'Note.'}, 'comment': 'Cell.'}

    """
    source = cell.get("source") if isinstance(cell, dict) else None
    if not isinstance(source, dict) or not _is_doi_url(source.get("url")):
        return
    url = source.pop("url")
    references = cell.get("references")
    if references is not None:
        if url not in references:
            raise ValueError(
                "cannot migrate system.electrochemicalCell.source.url: the cell "
                "has both url and references; resolve this manually before "
                "migrating."
            )
        if not source:
            del cell["source"]
        return
    # Rebuild the mapping to put the references at the position of the source.
    items = []
    for key, value in cell.items():
        if key == "source":
            items.append(("references", [url]))
            if source:
                items.append((key, value))
        else:
            items.append((key, value))
    cell.clear()
    cell.update(items)


#: Registered migrations, in ascending ``to_version`` order.
#: The temperature move is unreleased; its concrete version is stamped in when
#: the release is cut (see the ``finalize_migrations`` helper, added later).
MIGRATIONS: list[Migration] = [
    Migration(
        to_version="0.8.0",
        description=(
            "Move system.electrolyte.temperature to "
            "experimental.operationParameters.temperature"
        ),
        apply=_move_temperature_to_operation_parameters,
    ),
    Migration(
        to_version="0.9.0",
        description=(
            "Replace system.electrochemicalCell.cleaningProcedure with "
            "system.electrochemicalCell.preparationProcedure.description"
        ),
        apply=_cleaning_procedure_to_preparation_procedure,
    ),
    Migration(
        to_version="0.10.0",
        description=(
            "Replace system.electrochemicalCell.components and "
            "electrolyteContainer.components with parts"
        ),
        apply=_components_to_parts,
    ),
    Migration(
        to_version="0.10.0",
        description="Rename preparationProcedure.description to steps",
        apply=_preparation_description_to_steps,
    ),
    Migration(
        to_version=UNRELEASED,
        description=(
            "Replace url by references in preparationProcedure and experimental, "
            "and move a DOI URL of system.electrochemicalCell.source to "
            "system.electrochemicalCell.references"
        ),
        apply=_url_to_references,
    ),
]
