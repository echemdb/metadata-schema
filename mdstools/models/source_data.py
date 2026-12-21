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
from __future__ import annotations

import re
import sys
from datetime import date, datetime, time
from decimal import Decimal
from enum import Enum
from typing import Any, ClassVar, Literal, Optional, Union

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    RootModel,
    SerializationInfo,
    SerializerFunctionWrapHandler,
    field_validator,
    model_serializer,
)

metamodel_version = "1.11.0"


class ConfiguredBaseModel(BaseModel):
    model_config = ConfigDict(
        serialize_by_alias=True,
        validate_by_name=True,
        validate_assignment=True,
        validate_default=True,
        extra="allow",
        coerce_numbers_to_str=True,
        arbitrary_types_allowed=True,
        use_enum_values=True,
        strict=False,
    )


class LinkMLMeta(RootModel):
    root: dict[str, Any] = {}
    model_config = ConfigDict(frozen=True)

    def __getattr__(self, key: str):
        return getattr(self.root, key)

    def __getitem__(self, key: str):
        return self.root[key]

    def __setitem__(self, key: str, value):
        self.root[key] = value

    def __contains__(self, key: str) -> bool:
        return key in self.root


linkml_meta = LinkMLMeta(
    {
        "default_prefix": "https://echemdb.github.io/metadata-schema/source_data/",
        "default_range": "string",
        "description": "Metadata schema for source data files in echemdb.",
        "id": "https://echemdb.github.io/metadata-schema/source_data",
        "imports": [
            "linkml:types",
            "./curation",
            "./system",
            "./source",
            "./experimental",
            "./figure_description",
            "./data_description",
            "./general/comment",
        ],
        "name": "source_data",
        "prefixes": {
            "echemdb": {
                "prefix_prefix": "echemdb",
                "prefix_reference": "https://echemdb.github.io/metadata-schema/",
            },
            "linkml": {
                "prefix_prefix": "linkml",
                "prefix_reference": "https://w3id.org/linkml/",
            },
        },
        "source_file": "linkml/source_data.yaml",
    }
)


class CurationRole(str, Enum):
    """
    Role of a person in the data curation process.
    """

    experimentalist = "experimentalist"
    """
    A person that recorded the (meta)data.
    """
    curator = "curator"
    """
    A person that created a (meta)dataset from literature data.
    """
    reviewer = "reviewer"
    """
    A person that verified the (meta)data (usually literature data).
    """
    supervisor = "supervisor"
    """
    A person that supervised the experimentalist.
    """


class UncertaintyType(str, Enum):
    """
    Type of uncertainty measurement.
    """

    absolute = "absolute"
    """
    Absolute uncertainty value.
    """
    relative = "relative"
    """
    Relative uncertainty value.
    """


class ElectrodeFunction(str, Enum):
    """
    Role of the electrode in the electrochemical cell.
    """

    working_electrode = "working electrode"
    """
    Electrode where the reaction of interest occurs.
    """
    counter_electrode = "counter electrode"
    """
    Electrode that completes the circuit.
    """
    reference_electrode = "reference electrode"
    """
    Electrode providing a stable reference potential.
    """


class ComponentType(str, Enum):
    """
    Role or function of the component in the electrolyte.
    """

    solvent = "solvent"
    """
    The solvent.
    """
    salt = "salt"
    """
    A salt added the solvent.
    """
    acid = "acid"
    """
    An acid added to the solvent.
    """
    base = "base"
    """
    A base added to the solvent.
    """
    gas = "gas"
    """
    A gas passed through the solvent.
    """
    solute = "solute"
    """
    A solute added to the solvent, which is not a salt, acid, base or a gas, i.e., water.
    """


class ElectrolyteType(str, Enum):
    """
    Type of electrolyte defined by the solvent.
    """

    aqueous = "aqueous"
    """
    The solvent is water.
    """
    ionic_liquid = "ionic liquid"
    """
    The solvent is an ionic liquid.
    """
    non_aqueous = "non-aqueous"
    """
    The solvent is non-aqueous other than an ionic liquid, i.e., an organic compound.
    """
    solid = "solid"
    """
    A solid electrolyte.
    """


class SystemType(str, Enum):
    """
    Type of experimental system.
    """

    electrochemical = "electrochemical"
    """
    An electrochemical system consisting of electrodes, an electrolyte, and an electrochemical cell.
    """


class FigureDescriptionType(str, Enum):
    """
    Source or origin of the data.
    """

    digitized = "digitized"
    """
    Data extracted from a figure using software (e.g., svgdigitizer).
    """
    raw = "raw"
    """
    Original data as recorded by the instrument.
    """
    simulated = "simulated"
    """
    Data generated by simulation software.
    """
    processed = "processed"
    """
    Data generated by processing raw or simulated data.
    """


class FieldOrientation(str, Enum):
    """
    Axis orientation in plots.
    """

    horizontal = "horizontal"
    """
    Displayed on x-axis.
    """
    vertical = "vertical"
    """
    Displayed on y-axis.
    """


class Curation(ConfiguredBaseModel):
    """
    Details on the curation process of the data.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/curation"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    process: list[Process] = Field(
        default=...,
        description="""List of people involved in creating, recording, or curating this data.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["Curation"]}},
    )


class Process(ConfiguredBaseModel):
    """
    A person involved in the data curation process.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/curation"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    role: CurationRole = Field(
        default=...,
        description="""Role of the person in the data curation process.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Process"],
                "examples": [
                    {"value": "experimentalist"},
                    {"value": "curator"},
                    {"value": "reviewer"},
                    {"value": "supervisor"},
                ],
            }
        },
    )
    name: str = Field(
        default=...,
        description="""Full name of the person.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Process",
                    "Electrode",
                    "Component",
                    "Part",
                    "PartComponent",
                    "Instrumentation",
                    "Software",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "Jane Doe"}],
            }
        },
    )
    orcid: str = Field(
        default=...,
        description="""An URL containing the ORCID.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Process"],
                "examples": [{"value": "https://orcid.org/0000-0001-2345-6789"}],
            }
        },
    )
    date: Optional[date] = Field(
        default=None,
        description="""Date when the person performed their role (ISO 8601 format: YYYY-MM-DD).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Process"],
                "examples": [{"value": "2024-01-15"}],
            }
        },
    )


class Quantity(ConfiguredBaseModel):
    """
    A physical quantity with a value, unit, and optional uncertainty.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/general/quantity"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    value: Optional[float] = Field(
        default=None,
        description="""Numerical value of the quantity.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Quantity", "Uncertainty", "Purity"],
                "examples": [{"value": "0.5"}],
            }
        },
    )
    unit: Optional[str] = Field(
        default=None,
        description="""Unit of measurement following astropy's string notation (e.g., 'mol / l', 'V', 'mA / cm2'). Use an empty string for dimensionless quantities.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [
                    {"value": "mol / l"},
                    {"value": "V"},
                    {"value": "mA / cm2"},
                ],
            }
        },
    )
    uncertainty: Optional[Uncertainty] = Field(
        default=None,
        description="""Uncertainty information for a measured quantity.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["Quantity"]}},
    )
    calculation: Optional[str] = Field(
        default=None,
        description="""Method or formula used to calculate this quantity.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Quantity"],
                "examples": [{"value": "Obtained by multiplying U and I"}],
            }
        },
    )


class Uncertainty(ConfiguredBaseModel):
    """
    Uncertainty information for a measured quantity.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/general/quantity"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    value: Optional[float] = Field(
        default=None,
        description="""Symmetric uncertainty value (±).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Quantity", "Uncertainty", "Purity"],
                "examples": [{"value": "0.01"}],
            }
        },
    )
    unit: Optional[str] = Field(
        default=None,
        description="""Unit of the uncertainty value, following astropy's string notation. Use an empty string for dimensionless quantities.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "mol / l"}],
            }
        },
    )
    positiveValue: Optional[float] = Field(
        default=None,
        description="""Upper bound (+) for asymmetric uncertainties.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Uncertainty"],
                "examples": [{"value": "0.02"}],
            }
        },
    )
    negativeValue: Optional[float] = Field(
        default=None,
        description="""Lower bound (-) for asymmetric uncertainties.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Uncertainty"],
                "examples": [{"value": "0.01"}],
            }
        },
    )
    type: Optional[UncertaintyType] = Field(
        default=None,
        description="""Type of uncertainty (absolute or relative).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [{"value": "absolute"}, {"value": "relative"}],
            }
        },
    )


class Purity(ConfiguredBaseModel):
    """
    Purity specifications of a chemical component.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/general/purity"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    grade: Optional[str] = Field(
        default=None,
        description="""Quality grade designation.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Purity"],
                "examples": [{"value": "ACS reagent"}],
            }
        },
    )
    totalOrganicCarbon: Optional[Quantity] = Field(
        default=None,
        description="""Value for the total organic carbon content measurement.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Purity", "Atmosphere"],
                "examples": [{"value": "{value: 3, unit: ppb}"}],
            }
        },
    )
    totalIonConductivity: Optional[Quantity] = Field(
        default=None,
        description="""Value for the total ionic conductivity measurement.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Purity"],
                "examples": [{"value": "{value: 0.055, unit: uS / cm}"}],
            }
        },
    )
    value: Optional[float] = Field(
        default=None,
        description="""Purity value as a number.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Quantity", "Uncertainty", "Purity"],
                "examples": [{"value": "99.9"}],
            }
        },
    )
    unit: Optional[str] = Field(
        default=None,
        description="""Unit for purity value.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "pct"}],
            }
        },
    )
    container: Optional[str] = Field(
        default=None,
        description="""Name or identifier of the container in which the chemical is stored.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Purity"],
                "examples": [{"value": "Glass bottle, amber"}],
            }
        },
    )
    internalLot: Optional[str] = Field(
        default=None,
        description="""Internal LOT or batch number.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Purity"],
                "examples": [{"value": "LOT-2024-001"}],
            }
        },
    )
    url: Optional[str] = Field(
        default=None,
        description="""URL with further details on the purity or container.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Purity",
                    "ElectrodeSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Atmosphere",
                    "Source",
                    "Software",
                ],
                "examples": [
                    {"value": "https://your-chemical-supplier.com/specification/12345"}
                ],
            }
        },
    )
    refinement: Optional[str] = Field(
        default=None,
        description="""Description of additional purification or treatment performed.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Purity", "ComponentSource"],
                "examples": [{"value": "Triple distilled"}],
            }
        },
    )


class PreparationProcedure(ConfiguredBaseModel):
    """
    Procedures and methods used to prepare an object, such as an electrode, a cell, or an electrolyte, before the measurement.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/general/preparation_procedure",
            "slot_usage": {
                "references": {
                    "description": "Publications that describe the "
                    "preparation procedure, in the "
                    "order the source cites them. "
                    "Give each as a DOI URL "
                    "(https://doi.org/...) where the "
                    "work has a DOI. Works without a "
                    "URL are named in the comment.",
                    "examples": [
                        {"value": "['https://doi.org/10.1002/chem.201803418']"}
                    ],
                    "name": "references",
                }
            },
        }
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    references: Optional[list[str]] = Field(
        default=None,
        description="""Publications that describe the preparation procedure, in the order the source cites them. Give each as a DOI URL (https://doi.org/...) where the work has a DOI. Works without a URL are named in the comment.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "PreparationProcedure",
                    "ElectrochemicalCell",
                    "Experimental",
                ],
                "examples": [{"value": "['https://doi.org/10.1002/chem.201803418']"}],
            }
        },
    )
    steps: Optional[list[str]] = Field(
        default=None,
        description="""Steps of the preparation procedure, in the order in which they were performed.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["PreparationProcedure"],
                "examples": [
                    {
                        "value": "['Polished with 0.05 um alumina', 'Rinsed with "
                        "ultrapure water']"
                    }
                ],
            }
        },
    )


class Electrode(ConfiguredBaseModel):
    """
    An electrode used in the electrochemical cell, such as working, reference, counter, or collector electrode.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/system/electrode"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    name: str = Field(
        default=...,
        description="""Name or identifier for the electrode.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Process",
                    "Electrode",
                    "Component",
                    "Part",
                    "PartComponent",
                    "Instrumentation",
                    "Software",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "WE1"}],
            }
        },
    )
    function: str = Field(
        default=...,
        description="""Role of the electrode in the electrochemical cell. Typical values: working electrode, counter electrode, reference electrode.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Electrode"],
                "examples": [
                    {"value": "working electrode"},
                    {"value": "counter electrode"},
                    {"value": "reference electrode"},
                ],
            }
        },
    )
    redoxSystem: Optional[str] = Field(
        default=None,
        description="""Name of the reference electrode redox system (RHE, SCE, Ag/AgCl, etc.).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Electrode"],
                "examples": [{"value": "RHE"}, {"value": "Ag/AgCl"}, {"value": "SCE"}],
            }
        },
    )
    description: Optional[str] = Field(
        default=None,
        description="""Detailed description of the electrode (especially for custom-made electrodes).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Shape",
                    "Part",
                    "PartComponent",
                    "ElectrolyteContainer",
                    "Atmosphere",
                    "Control",
                    "Experimental",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [
                    {
                        "value": "Home-made Pt wire electrode, flame-annealed before "
                        "use"
                    }
                ],
            }
        },
    )
    geometricElectrolyteContactArea: Optional[Quantity] = Field(
        default=None,
        description="""Geometric surface area of electrode in contact with electrolyte.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Electrode"],
                "examples": [{"value": "{value: 0.196, unit: cm2}"}],
            }
        },
    )
    purity: Optional[Purity] = Field(
        default=None,
        description="""Purity specifications of the electrode material.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "ElectrodeSource",
                    "Component",
                    "ComponentSource",
                ]
            }
        },
    )
    preparationProcedure: Optional[PreparationProcedure] = Field(
        default=None,
        description="""Procedures used to prepare the electrode before measurement.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Electrode", "Electrolyte", "ElectrochemicalCell"]
            }
        },
    )
    shape: Optional[Shape] = Field(
        default=None,
        description="""Physical shape and dimensions of the electrode.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["Electrode"]}},
    )
    source: Optional[ElectrodeSource] = Field(
        default=None,
        description="""Source and supplier information for the electrode.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Component",
                    "PartComponent",
                    "ElectrochemicalCell",
                    "SourceData",
                ]
            }
        },
    )
    type: Optional[str] = Field(
        default=None,
        description="""Type of electrode, such as single crystal, powder catalyst, metal sheet, or metal wire.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [
                    {"value": "single crystal"},
                    {"value": "powder catalyst"},
                    {"value": "metal wire"},
                ],
            }
        },
    )
    material: Optional[str] = Field(
        default=None,
        description="""Chemical symbol or abbreviation of the electrode material.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Electrode", "PartComponent"],
                "examples": [{"value": "Pt"}, {"value": "Au"}, {"value": "GC"}],
            }
        },
    )
    crystallographicOrientation: Optional[str] = Field(
        default=None,
        description="""Miller indices of the surface orientation or 'poly' for polycrystalline. Always use spaces for value separation.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Electrode"],
                "examples": [{"value": "(1 1 1)"}, {"value": "poly"}],
            }
        },
    )


class ElectrodeSource(ConfiguredBaseModel):
    """
    Information about the source and supplier of the electrode.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/system/electrode"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    manufacturer: Optional[str] = Field(
        default=None,
        description="""Name of the electrode manufacturer.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "Your Favorite Crystals GmbH"}],
            }
        },
    )
    lot: Optional[str] = Field(
        default=None,
        description="""LOT or batch number.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                ],
                "examples": [{"value": "LOT-2024-PT111"}],
            }
        },
    )
    purity: Optional[Purity] = Field(
        default=None,
        description="""Purity specifications from the manufacturer or supplier.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "ElectrodeSource",
                    "Component",
                    "ComponentSource",
                ]
            }
        },
    )
    model: Optional[str] = Field(
        default=None,
        description="""Model number or designation.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "PT111-10"}],
            }
        },
    )
    url: Optional[str] = Field(
        default=None,
        description="""URL to product specification or datasheet.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Purity",
                    "ElectrodeSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Atmosphere",
                    "Source",
                    "Software",
                ],
                "examples": [
                    {"value": "https://your-crystal-supplier.com/product/pt111"}
                ],
            }
        },
    )
    supplier: Optional[str] = Field(
        default=None,
        description="""Name of the supplier.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "Chemicals & More Inc."}],
            }
        },
    )


class Shape(ConfiguredBaseModel):
    """
    Physical dimensions and shape of the electrode.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/system/electrode"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    type: Optional[str] = Field(
        default=None,
        description="""Type or shape of electrode.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [{"value": "disc"}, {"value": "wire"}, {"value": "rod"}],
            }
        },
    )
    height: Optional[Quantity] = Field(
        default=None,
        description="""Height of the electrode.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Shape"],
                "examples": [{"value": "{value: 5, unit: mm}"}],
            }
        },
    )
    diameter: Optional[Quantity] = Field(
        default=None,
        description="""Diameter of the electrode (for cylindrical shapes).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Shape"],
                "examples": [{"value": "{value: 5, unit: mm}"}],
            }
        },
    )
    length: Optional[Quantity] = Field(
        default=None,
        description="""Length of the electrode.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Shape"],
                "examples": [{"value": "{value: 10, unit: mm}"}],
            }
        },
    )
    description: Optional[str] = Field(
        default=None,
        description="""Detailed description of the electrode shape.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Shape",
                    "Part",
                    "PartComponent",
                    "ElectrolyteContainer",
                    "Atmosphere",
                    "Control",
                    "Experimental",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "Hemispherical tip"}],
            }
        },
    )


class Component(ConfiguredBaseModel):
    """
    A chemical component of the electrolyte solution.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/general/component"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    name: str = Field(
        default=...,
        description="""Name or identifier of the chemical component (trivial name, formula, or IUPAC name).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Process",
                    "Electrode",
                    "Component",
                    "Part",
                    "PartComponent",
                    "Instrumentation",
                    "Software",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "H2SO4"}],
            }
        },
    )
    type: ComponentType = Field(
        default=...,
        description="""Role or function of the component in the electrolyte.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [
                    {"value": "solvent"},
                    {"value": "salt"},
                    {"value": "acid"},
                    {"value": "base"},
                    {"value": "gas"},
                ],
            }
        },
    )
    chemicalIdentifiers: Optional[ChemicalIdentifiers] = Field(
        default=None,
        description="""Standard chemical identifiers (CAS, SMILES, InChI, etc.) for unambiguous identification.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["Component"]}},
    )
    concentration: Optional[Quantity] = Field(
        default=None,
        description="""Concentration of the component in the electrolyte.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Component"],
                "examples": [{"value": "{value: 0.1, unit: mol / l}"}],
            }
        },
    )
    source: Optional[ComponentSource] = Field(
        default=None,
        description="""Information about the supplier and supplied quality of the chemical.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Component",
                    "PartComponent",
                    "ElectrochemicalCell",
                    "SourceData",
                ]
            }
        },
    )
    purity: Optional[Purity] = Field(
        default=None,
        description="""Purity level of the chemical component after the purification process.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "ElectrodeSource",
                    "Component",
                    "ComponentSource",
                ]
            }
        },
    )
    partialPressure: Optional[Quantity] = Field(
        default=None,
        description="""Partial pressure of a gaseous / volatile component.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Component"],
                "examples": [{"value": "{value: 1, unit: bar}"}],
            }
        },
    )
    proportion: Optional[Quantity] = Field(
        default=None,
        description="""Proportion of the component (e.g., volume percent, mole fraction).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Component"],
                "examples": [{"value": "{value: 50, unit: pct}"}],
            }
        },
    )
    flow: Optional[Quantity] = Field(
        default=None,
        description="""Flow rate for gaseous components.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Component", "MassTransport"],
                "examples": [{"value": "{value: 50, unit: ml / min}"}],
            }
        },
    )
    pressure: Optional[Quantity] = Field(
        default=None,
        description="""Pressure for gaseous components.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Component"],
                "examples": [{"value": "{value: 1.013, unit: bar}"}],
            }
        },
    )


class ComponentSource(ConfiguredBaseModel):
    """
    Information about the source and quality of the chemical component.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/general/component"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    supplier: Optional[str] = Field(
        default=None,
        description="""Name of the company that supplied the chemical.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "Your Chemical Supplier Inc."}],
            }
        },
    )
    manufacturer: Optional[str] = Field(
        default=None,
        description="""Name of the company or organization that manufactured the chemical.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "Organic Chemistry II - Bar Group"}],
            }
        },
    )
    lot: Optional[str] = Field(
        default=None,
        description="""LOT or batch number provided by the manufacturer or supplier for traceability.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                ],
                "examples": [{"value": "LOT12345"}],
            }
        },
    )
    purity: Optional[Purity] = Field(
        default=None,
        description="""Stated purity level from the supplier or manufacturer.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "ElectrodeSource",
                    "Component",
                    "ComponentSource",
                ]
            }
        },
    )
    refinement: Optional[str] = Field(
        default=None,
        description="""Any additional purification or treatment performed.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Purity", "ComponentSource"],
                "examples": [{"value": "Recrystallized from ethanol"}],
            }
        },
    )
    quality: Optional[str] = Field(
        default=None,
        description="""Quality grade of the chemical.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["ComponentSource"],
                "examples": [{"value": "ACS reagent grade"}],
            }
        },
    )


class Part(ConfiguredBaseModel):
    """
    A functional part of an object, such as the cell body, an O-ring or a capillary of a cell, or a flask in which the electrolyte was prepared. A part consists of one or more components, one for each material.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/general/part"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    name: str = Field(
        default=...,
        description="""Name of the part, preferably as used in the source.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Process",
                    "Electrode",
                    "Component",
                    "Part",
                    "PartComponent",
                    "Instrumentation",
                    "Software",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [
                    {"value": "cell body"},
                    {"value": "O-ring"},
                    {"value": "Luggin capillary"},
                ],
            }
        },
    )
    type: Optional[str] = Field(
        default=None,
        description="""Generic category of the part, which makes parts comparable across sources. Typical values: vessel, seal, capillary, tubing, reservoir, gas inlet, holder, frit, membrane, window, flask, bottle.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [
                    {"value": "vessel"},
                    {"value": "seal"},
                    {"value": "capillary"},
                ],
            }
        },
    )
    description: Optional[str] = Field(
        default=None,
        description="""Detailed description of the part, such as its function or dimensions.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Shape",
                    "Part",
                    "PartComponent",
                    "ElectrolyteContainer",
                    "Atmosphere",
                    "Control",
                    "Experimental",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [
                    {"value": "Seals the cell body against the working electrode."}
                ],
            }
        },
    )
    components: Optional[list[PartComponent]] = Field(
        default=None,
        description="""Components of the part, one for each material. A part made of a single material has one component, a Teflon-covered Viton O-ring has two.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["Part", "Electrolyte", "Atmosphere"]}
        },
    )


class PartComponent(ConfiguredBaseModel):
    """
    A component of a part, made of a single material.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/general/part"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    name: Optional[str] = Field(
        default=None,
        description="""Name of the component.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Process",
                    "Electrode",
                    "Component",
                    "Part",
                    "PartComponent",
                    "Instrumentation",
                    "Software",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "core"}, {"value": "coating"}],
            }
        },
    )
    material: Optional[str] = Field(
        default=None,
        description="""Material of the component, as named in the source (not normalized).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Electrode", "PartComponent"],
                "examples": [
                    {"value": "borosilicate glass"},
                    {"value": "Teflon"},
                    {"value": "Kel-F"},
                    {"value": "Viton"},
                ],
            }
        },
    )
    description: Optional[str] = Field(
        default=None,
        description="""Detailed description of the component.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Shape",
                    "Part",
                    "PartComponent",
                    "ElectrolyteContainer",
                    "Atmosphere",
                    "Control",
                    "Experimental",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "Cation exchange membrane."}],
            }
        },
    )
    source: Optional[PartComponentSource] = Field(
        default=None,
        description="""Source and supplier information for the component.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Component",
                    "PartComponent",
                    "ElectrochemicalCell",
                    "SourceData",
                ]
            }
        },
    )


class PartComponentSource(ConfiguredBaseModel):
    """
    Information about the source and supplier of a component of a part.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/general/part"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    manufacturer: Optional[str] = Field(
        default=None,
        description="""Name of the manufacturer.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "Chemours"}],
            }
        },
    )
    supplier: Optional[str] = Field(
        default=None,
        description="""Name of the supplier.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "Chemicals & More Inc."}],
            }
        },
    )
    model: Optional[str] = Field(
        default=None,
        description="""Model, product or part number.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "N117"}],
            }
        },
    )
    lot: Optional[str] = Field(
        default=None,
        description="""LOT or batch number.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                ],
                "examples": [{"value": "LOT-2024-117"}],
            }
        },
    )
    url: Optional[str] = Field(
        default=None,
        description="""URL to the product page or datasheet.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Purity",
                    "ElectrodeSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Atmosphere",
                    "Source",
                    "Software",
                ],
                "examples": [
                    {"value": "https://your-membrane-supplier.com/product/n117"}
                ],
            }
        },
    )


class Electrolyte(ConfiguredBaseModel):
    """
    The properties and components of the electrolyte solution.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/system/electrolyte"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    type: ElectrolyteType = Field(
        default=...,
        description="""Type of electrolyte defined by the solvent.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [
                    {"value": "aqueous"},
                    {"value": "non-aqueous"},
                    {"value": "ionic liquid"},
                    {"value": "solid"},
                ],
            }
        },
    )
    electrolyteContainer: Optional[ElectrolyteContainer] = Field(
        default=None,
        description="""Container used to prepare or store the electrolyte before the measurement.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["Electrolyte"]}},
    )
    components: Optional[list[Component]] = Field(
        default=None,
        description="""Chemical components of the electrolyte including solvents, salts, acids, bases, and gases.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["Part", "Electrolyte", "Atmosphere"]}
        },
    )
    ph: Optional[Quantity] = Field(
        default=None,
        description="""pH value of the electrolyte solution.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Electrolyte"],
                "examples": [{"value": "{value: 1, unit: ''}"}],
            }
        },
    )
    preparationProcedure: Optional[PreparationProcedure] = Field(
        default=None,
        description="""Procedures used to prepare the electrolyte, such as purification or degassing, before the measurement.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Electrode", "Electrolyte", "ElectrochemicalCell"],
                "examples": [
                    {
                        "value": "{steps: ['Prepared from ultrapure water and suprapur "
                        "HClO4', 'Purged with Ar for 30 min']}"
                    }
                ],
            }
        },
    )


class ElectrolyteContainer(ConfiguredBaseModel):
    """
    Vessels used to prepare or store the electrolyte before the measurement. A reservoir that is part of the cell system, such as in a flow cell, is a part of the electrochemical cell instead.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/system/electrolyte"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    description: Optional[str] = Field(
        default=None,
        description="""The vessels in which the supplying electrolyte was prepared or stored before the measurement.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Shape",
                    "Part",
                    "PartComponent",
                    "ElectrolyteContainer",
                    "Atmosphere",
                    "Control",
                    "Experimental",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [
                    {
                        "value": "Prepared in a volumetric flask and stored in a "
                        "bottle."
                    }
                ],
            }
        },
    )
    parts: Optional[list[Part]] = Field(
        default=None,
        description="""Vessels in which the electrolyte was prepared or stored, each with the materials it is made of.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["ElectrolyteContainer", "ElectrochemicalCell"]
            }
        },
    )


class ElectrochemicalCell(ConfiguredBaseModel):
    """
    Description of the electrochemical cell setup and configuration.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/system/electrochemical_cell",
            "slot_usage": {
                "references": {
                    "description": "Publications that describe the "
                    "cell, in the order the source "
                    "cites them. Give each as a DOI "
                    "URL (https://doi.org/...) where "
                    "the work has a DOI. Works "
                    "without a URL are named in the "
                    "comment. The product page of a "
                    "commercial cell belongs to "
                    "source.url.",
                    "examples": [
                        {"value": "['https://doi.org/10.1002/chem.201803418']"}
                    ],
                    "name": "references",
                }
            },
        }
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    references: Optional[list[str]] = Field(
        default=None,
        description="""Publications that describe the cell, in the order the source cites them. Give each as a DOI URL (https://doi.org/...) where the work has a DOI. Works without a URL are named in the comment. The product page of a commercial cell belongs to source.url.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "PreparationProcedure",
                    "ElectrochemicalCell",
                    "Experimental",
                ],
                "examples": [{"value": "['https://doi.org/10.1002/chem.201803418']"}],
            }
        },
    )
    type: Optional[str] = Field(
        default=None,
        description="""Type of electrochemical cell, such as H-cell, beaker glass, flow cell.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [
                    {"value": "H-cell"},
                    {"value": "beaker glass"},
                    {"value": "flow cell"},
                ],
            }
        },
    )
    parts: Optional[list[Part]] = Field(
        default=None,
        description="""Parts of the cell that are in contact with the electrolyte, each with the materials it is made of. This includes reservoirs and tubing that are part of the cell system, such as in a flow cell. A vessel in which the electrolyte was only prepared or stored belongs to the electrolyteContainer of the electrolyte.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["ElectrolyteContainer", "ElectrochemicalCell"]
            }
        },
    )
    cellDescription: Optional[str] = Field(
        default=None,
        description="""Detailed description of the cell configuration.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["ElectrochemicalCell"],
                "examples": [
                    {"value": "Three-electrode setup with glass cell and Teflon " "cap"}
                ],
            }
        },
    )
    preparationProcedure: Optional[PreparationProcedure] = Field(
        default=None,
        description="""Procedures used to prepare the cell, such as cleaning, before the measurement.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Electrode", "Electrolyte", "ElectrochemicalCell"],
                "examples": [
                    {
                        "value": "{steps: ['Cleaned with aqua regia', 'Rinsed with "
                        "ultrapure water', 'Dried in Ar stream']}"
                    }
                ],
            }
        },
    )
    source: Optional[ElectrochemicalCellSource] = Field(
        default=None,
        description="""Source and supplier information for a commercial cell.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Component",
                    "PartComponent",
                    "ElectrochemicalCell",
                    "SourceData",
                ]
            }
        },
    )


class ElectrochemicalCellSource(ConfiguredBaseModel):
    """
    Information about the source and supplier of a commercial electrochemical cell.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/system/electrochemical_cell"
        }
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    manufacturer: Optional[str] = Field(
        default=None,
        description="""Name of the manufacturer.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "Your Favorite Cells GmbH"}],
            }
        },
    )
    supplier: Optional[str] = Field(
        default=None,
        description="""Name of the supplier.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "Chemicals & More Inc."}],
            }
        },
    )
    model: Optional[str] = Field(
        default=None,
        description="""Model, product or part number.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "H-CELL-100"}],
            }
        },
    )
    lot: Optional[str] = Field(
        default=None,
        description="""LOT or batch number.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                ],
                "examples": [{"value": "LOT-2024-H100"}],
            }
        },
    )
    url: Optional[str] = Field(
        default=None,
        description="""URL of the product page or technical documentation of a commercial cell. Publications that describe the cell belong to the references of the cell.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Purity",
                    "ElectrodeSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Atmosphere",
                    "Source",
                    "Software",
                ],
                "examples": [
                    {"value": "https://your-cell-supplier.com/product/h-cell"}
                ],
            }
        },
    )


class ChemicalIdentifiers(ConfiguredBaseModel):
    """
    Standard chemical identifiers for unambiguous identification of compounds.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/general/chemical_identifiers"
        }
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    cas: Optional[str] = Field(
        default=None,
        description="""CAS Registry Number (Chemical Abstracts Service identifier).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["ChemicalIdentifiers"],
                "examples": [{"value": "7664-93-9"}],
            }
        },
    )
    inchi: Optional[str] = Field(
        default=None,
        description="""InChI (International Chemical Identifier) string.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["ChemicalIdentifiers"],
                "examples": [{"value": "InChI=1S/H2O4S/c1-5(2,3)4/h(H2,1,2,3,4)"}],
            }
        },
    )
    inchikey: Optional[str] = Field(
        default=None,
        description="""InChIKey (hashed InChI for easier searching).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["ChemicalIdentifiers"],
                "examples": [{"value": "QAOWNCQODCNURD-UHFFFAOYSA-N"}],
            }
        },
    )
    smiles: Optional[str] = Field(
        default=None,
        description="""SMILES (Simplified Molecular Input Line Entry System).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["ChemicalIdentifiers"],
                "examples": [{"value": "[Cl-].[Cl-].[Ca+2]"}],
            }
        },
    )


class Atmosphere(ConfiguredBaseModel):
    """
    Atmospheric conditions and gas composition during the experiment.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/system/atmosphere"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    type: Optional[str] = Field(
        default=None,
        description="""Type of atmospheric condition, such as inert (Ar saturated), ambient, UHV (ultra high vacuum).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [
                    {"value": "inert"},
                    {"value": "ambient"},
                    {"value": "UHV"},
                ],
            }
        },
    )
    totalOrganicCarbon: Optional[Quantity] = Field(
        default=None,
        description="""Total organic carbon content measurement in the atmosphere.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Purity", "Atmosphere"],
                "examples": [{"value": "{value: 3, unit: ppb}"}],
            }
        },
    )
    components: Optional[list[Component]] = Field(
        default=None,
        description="""Gas components present in the atmosphere.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["Part", "Electrolyte", "Atmosphere"]}
        },
    )
    url: Optional[str] = Field(
        default=None,
        description="""URL with further details on the atmospheric setup or control system.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Purity",
                    "ElectrodeSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Atmosphere",
                    "Source",
                    "Software",
                ],
                "examples": [
                    {"value": "https://doi.org/10.1234/atmosphere-protocol.2024"}
                ],
            }
        },
    )
    description: Optional[str] = Field(
        default=None,
        description="""Detailed description of the atmospheric conditions.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Shape",
                    "Part",
                    "PartComponent",
                    "ElectrolyteContainer",
                    "Atmosphere",
                    "Control",
                    "Experimental",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [
                    {"value": "Argon purged for 30 minutes before measurement"}
                ],
            }
        },
    )


class System(ConfiguredBaseModel):
    """
    Description of the experimental system including electrodes, electrolyte, and environmental conditions.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/system"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    type: SystemType = Field(
        default=...,
        description="""Type of experimental system.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [{"value": "electrochemical"}],
            }
        },
    )
    electrolyte: Electrolyte = Field(
        default=...,
        description="""The electrolyte solution used in the experiment.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["System"]}},
    )
    electrodes: list[Electrode] = Field(
        default=...,
        description="""List of electrodes used in the electrochemical cell (working, reference, counter electrodes, ring electrodes).""",
        json_schema_extra={"linkml_meta": {"domain_of": ["System"]}},
    )
    electrochemicalCell: Optional[ElectrochemicalCell] = Field(
        default=None,
        description="""Description of the electrochemical cell and its configuration.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["System"]}},
    )
    atmosphere: Optional[Atmosphere] = Field(
        default=None,
        description="""Atmospheric conditions during the experiment.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["System"]}},
    )


class Source(ConfiguredBaseModel):
    """
    Information about the source publication or dataset.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/source"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    citationKey: str = Field(
        default=...,
        description="""Unique citation key for bibliographic reference, usually <FirstAuthorName>_<Year>_<FirstWordOfTitle>_<FirstPageNumber>.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Source"],
                "examples": [{"value": "electrobear_2024_electrochemistry_563"}],
            }
        },
    )
    url: str = Field(
        default=...,
        description="""DOI (URL) to the publication or dataset.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Purity",
                    "ElectrodeSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Atmosphere",
                    "Source",
                    "Software",
                ],
                "examples": [{"value": "https://doi.org/10.1234/example.2024"}],
            }
        },
    )
    techniques: Optional[list[str]] = Field(
        default=None,
        description="""Experimental techniques used in the study.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Source"],
                "examples": [{"value": "CV"}, {"value": "EIS"}, {"value": "CA"}],
            }
        },
    )
    figure: Optional[str] = Field(
        default=None,
        description="""Figure number or identifier from the source including subfigure label.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Source"],
                "examples": [{"value": "Figure 2a"}],
            }
        },
    )
    originalFilename: Optional[str] = Field(
        default=None,
        description="""Original filename of the data file.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Source"],
                "examples": [{"value": "2023-04-24_cv_data_001.csv"}],
            }
        },
    )
    bibdata: Optional[str] = Field(
        default=None,
        description="""BibTeX bibliographic data.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Source"],
                "examples": [
                    {
                        "value": "@article{electrobear_2024_electrochemistry_563, "
                        "title={...}, ...}"
                    }
                ],
            }
        },
    )
    curve: Optional[str] = Field(
        default=None,
        description="""Specific curve or trace identifier within a figure.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Source"],
                "examples": [{"value": "blue"}, {"value": "solid"}, {"value": "1"}],
            }
        },
    )


class Instrumentation(ConfiguredBaseModel):
    """
    The instruments used to perform the experiment.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/experimental/instrumentation"
        }
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    type: Optional[str] = Field(
        default=None,
        description="""Type or category of instrument.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [
                    {"value": "potentiostat"},
                    {"value": "rotator"},
                    {"value": "mass spectrometer"},
                ],
            }
        },
    )
    manufacturer: Optional[str] = Field(
        default=None,
        description="""Manufacturer of the instrument.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "Awesome Supplier Inc."}],
            }
        },
    )
    name: str = Field(
        default=...,
        description="""Name or identifier of the instrument.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Process",
                    "Electrode",
                    "Component",
                    "Part",
                    "PartComponent",
                    "Instrumentation",
                    "Software",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "Poti05"}],
            }
        },
    )
    model: Optional[str] = Field(
        default=None,
        description="""Model number or designation.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "P302NX5"}],
            }
        },
    )
    supplier: Optional[str] = Field(
        default=None,
        description="""Supplier of the instrument.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "ElectrodeSource",
                    "ComponentSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Instrumentation",
                ],
                "examples": [{"value": "Awesome Supplier Inc."}],
            }
        },
    )


class OperationParameters(ConfiguredBaseModel):
    """
    Parameters describing how the measurement was operated, such as thermal control of the electrolyte and forced mass transport at the electrode.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/experimental/operation"
        }
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    temperature: Optional[ControlledQuantity] = Field(
        default=None,
        description="""Temperature of the electrolyte and how it was controlled.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["OperationParameters"]}},
    )
    massTransport: Optional[MassTransport] = Field(
        default=None,
        description="""Forced-convection modes used to induce mass transport.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["OperationParameters"]}},
    )


class Control(ConfiguredBaseModel):
    """
    How a parameter was actively controlled during the measurement, including a reference to the controlling instrument.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/experimental/operation"
        }
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    instrument: Optional[str] = Field(
        default=None,
        description="""Name of the controlling instrument. Must match the name of an entry under experimental.instrumentation (Instrumentation.name).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Control"],
                "examples": [{"value": "Rotator1"}],
            }
        },
    )
    description: Optional[str] = Field(
        default=None,
        description="""Additional details about how the parameter was controlled.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Shape",
                    "Part",
                    "PartComponent",
                    "ElectrolyteContainer",
                    "Atmosphere",
                    "Control",
                    "Experimental",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "Jacketed cell with circulating water bath"}],
            }
        },
    )


class ControlledQuantity(Quantity):
    """
    A physical quantity that was actively controlled by an instrument.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/experimental/operation"
        }
    )

    control: Optional[Control] = Field(
        default=None,
        description="""How the quantity was controlled.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["ControlledQuantity", "ControlledOperation"]}
        },
    )
    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    value: Optional[float] = Field(
        default=None,
        description="""Numerical value of the quantity.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Quantity", "Uncertainty", "Purity"],
                "examples": [{"value": "0.5"}],
            }
        },
    )
    unit: Optional[str] = Field(
        default=None,
        description="""Unit of measurement following astropy's string notation (e.g., 'mol / l', 'V', 'mA / cm2'). Use an empty string for dimensionless quantities.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [
                    {"value": "mol / l"},
                    {"value": "V"},
                    {"value": "mA / cm2"},
                ],
            }
        },
    )
    uncertainty: Optional[Uncertainty] = Field(
        default=None,
        description="""Uncertainty information for a measured quantity.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["Quantity"]}},
    )
    calculation: Optional[str] = Field(
        default=None,
        description="""Method or formula used to calculate this quantity.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Quantity"],
                "examples": [{"value": "Obtained by multiplying U and I"}],
            }
        },
    )


class ControlledOperation(ConfiguredBaseModel):
    """
    Base class for a controlled operation characterised by one or more quantities, sharing a single control block.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "abstract": True,
            "from_schema": "https://echemdb.github.io/metadata-schema/experimental/operation",
        }
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    control: Optional[Control] = Field(
        default=None,
        description="""How the operation was controlled.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["ControlledQuantity", "ControlledOperation"]}
        },
    )


class MassTransport(ConfiguredBaseModel):
    """
    Forced-convection modes inducing mass transport during the measurement.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/experimental/operation"
        }
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    rotation: Optional[Rotation] = Field(
        default=None,
        description="""Rotating (disc) electrode, e.g. RDE or RRDE.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["MassTransport"]}},
    )
    flow: Optional[Flow] = Field(
        default=None,
        description="""Forced electrolyte flow, e.g. a flow or channel cell.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["Component", "MassTransport"]}
        },
    )
    ultrasound: Optional[Ultrasound] = Field(
        default=None,
        description="""Ultrasound applied to the electrolyte (sonoelectrochemistry).""",
        json_schema_extra={"linkml_meta": {"domain_of": ["MassTransport"]}},
    )
    stirring: Optional[Stirring] = Field(
        default=None,
        description="""Stirring of the electrolyte, e.g. with a magnetic stirrer.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["MassTransport"]}},
    )


class Rotation(ControlledOperation):
    """
    Rotation of a rotating (disc) electrode.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/experimental/operation"
        }
    )

    rate: Optional[Quantity] = Field(
        default=None,
        description="""Rotation rate of the electrode.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Rotation", "Flow", "Stirring"],
                "examples": [{"value": "{value: 1600, unit: 1 / min}"}],
            }
        },
    )
    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    control: Optional[Control] = Field(
        default=None,
        description="""How the operation was controlled.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["ControlledQuantity", "ControlledOperation"]}
        },
    )


class Flow(ControlledOperation):
    """
    Forced flow of the electrolyte.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/experimental/operation"
        }
    )

    rate: Optional[Quantity] = Field(
        default=None,
        description="""Volumetric or linear flow rate of the electrolyte.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Rotation", "Flow", "Stirring"],
                "examples": [{"value": "{value: 10, unit: ml / min}"}],
            }
        },
    )
    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    control: Optional[Control] = Field(
        default=None,
        description="""How the operation was controlled.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["ControlledQuantity", "ControlledOperation"]}
        },
    )


class Stirring(ControlledOperation):
    """
    Stirring of the electrolyte.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/experimental/operation"
        }
    )

    rate: Optional[Quantity] = Field(
        default=None,
        description="""Stirring rate.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Rotation", "Flow", "Stirring"],
                "examples": [{"value": "{value: 400, unit: 1 / min}"}],
            }
        },
    )
    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    control: Optional[Control] = Field(
        default=None,
        description="""How the operation was controlled.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["ControlledQuantity", "ControlledOperation"]}
        },
    )


class Ultrasound(ControlledOperation):
    """
    Ultrasound applied to the electrolyte.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/experimental/operation"
        }
    )

    power: Optional[Quantity] = Field(
        default=None,
        description="""Acoustic power of the ultrasound source.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Ultrasound"],
                "examples": [{"value": "{value: 20, unit: W}"}],
            }
        },
    )
    frequency: Optional[Quantity] = Field(
        default=None,
        description="""Frequency of the ultrasound.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Ultrasound"],
                "examples": [{"value": "{value: 20, unit: kHz}"}],
            }
        },
    )
    amplitude: Optional[Quantity] = Field(
        default=None,
        description="""Amplitude of the ultrasound source, e.g. as horn displacement or as a percentage of the maximum.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Ultrasound"],
                "examples": [{"value": "{value: 40, unit: percent}"}],
            }
        },
    )
    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    control: Optional[Control] = Field(
        default=None,
        description="""How the operation was controlled.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["ControlledQuantity", "ControlledOperation"]}
        },
    )


class Experimental(ConfiguredBaseModel):
    """
    Details about the configuration of the experimental setup.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/experimental",
            "slot_usage": {
                "references": {
                    "description": "Publications that describe the "
                    "experimental setup or the "
                    "measurement procedure, in the "
                    "order the source cites them. "
                    "Give each as a DOI URL "
                    "(https://doi.org/...) where the "
                    "work has a DOI. Works without a "
                    "URL are named in the comment. "
                    "An electronic lab notebook "
                    "entry belongs to eln.",
                    "examples": [
                        {"value": "['https://doi.org/10.1016/0039-6028(85)90985-9']"}
                    ],
                    "name": "references",
                }
            },
        }
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    references: Optional[list[str]] = Field(
        default=None,
        description="""Publications that describe the experimental setup or the measurement procedure, in the order the source cites them. Give each as a DOI URL (https://doi.org/...) where the work has a DOI. Works without a URL are named in the comment. An electronic lab notebook entry belongs to eln.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "PreparationProcedure",
                    "ElectrochemicalCell",
                    "Experimental",
                ],
                "examples": [
                    {"value": "['https://doi.org/10.1016/0039-6028(85)90985-9']"}
                ],
            }
        },
    )
    tags: Optional[list[str]] = Field(
        default=None,
        description="""Keywords or tags describing the experiment, such as BCV, ORR, COOR, XPS, or MS.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Experimental"],
                "examples": [
                    {"value": "BCV"},
                    {"value": "ORR"},
                    {"value": "COOR"},
                    {"value": "FAOR"},
                ],
            }
        },
    )
    instrumentation: Optional[list[Instrumentation]] = Field(
        default=None,
        description="""Instruments and equipment used in the experiment.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["Experimental"]}},
    )
    description: Optional[str] = Field(
        default=None,
        description="""Detailed description of the experimental setup and conditions.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Shape",
                    "Part",
                    "PartComponent",
                    "ElectrolyteContainer",
                    "Atmosphere",
                    "Control",
                    "Experimental",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [
                    {
                        "value": "Cyclic voltammetry performed at room temperature with "
                        "50 mV/s scan rate"
                    }
                ],
            }
        },
    )
    operationParameters: Optional[OperationParameters] = Field(
        default=None,
        description="""Parameters describing how the measurement was operated, such as temperature control and forced mass transport.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["Experimental"]}},
    )


class FigureDescription(ConfiguredBaseModel):
    """
    Description of the data to a figure or plot including data type and measurement details.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/figure_description"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    type: FigureDescriptionType = Field(
        default=...,
        description="""Source or origin of the data, such as digitized, raw, simulated, or processed.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [
                    {"value": "raw"},
                    {"value": "digitized"},
                    {"value": "simulated"},
                    {"value": "processed"},
                ],
            }
        },
    )
    measurementType: Optional[str] = Field(
        default=None,
        description="""Acronym type for the measurement performed, such as CV, EIS, XPS, etc.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["FigureDescription"],
                "examples": [{"value": "CV"}, {"value": "EIS"}, {"value": "LSV"}],
            }
        },
    )
    simultaneousMeasurements: Optional[list[str]] = Field(
        default=None,
        description="""Other measurements performed simultaneously, such as ring current, IR, Raman, ICP-MS.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["FigureDescription"],
                "examples": [{"value": "DEMS"}, {"value": "Raman"}],
            }
        },
    )
    fields: Optional[list[DataField]] = Field(
        default=None,
        description="""Description of data fields/columns in the figure.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["FigureDescription"]}},
    )
    scanRate: Optional[Quantity] = Field(
        default=None,
        description="""The rate at which the data has been recorded.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["FigureDescription"],
                "examples": [{"value": "{value: 50, unit: mV / s}"}],
            }
        },
    )
    software: Optional[Software] = Field(
        default=None,
        description="""Software that created the data, e.g., recorded it with an instrument, digitized it from a figure, simulated it, or processed it.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["FigureDescription"]}},
    )


class Software(ConfiguredBaseModel):
    """
    Software used to create the data.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/figure_description"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    name: str = Field(
        default=...,
        description="""Name of the software.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Process",
                    "Electrode",
                    "Component",
                    "Part",
                    "PartComponent",
                    "Instrumentation",
                    "Software",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "svgdigitizer"}],
            }
        },
    )
    version: str = Field(
        default=...,
        description="""Version of the software.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Software"],
                "examples": [{"value": "0.14.5"}],
            }
        },
    )
    url: Optional[str] = Field(
        default=None,
        description="""URL of the software, e.g., its repository.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Purity",
                    "ElectrodeSource",
                    "PartComponentSource",
                    "ElectrochemicalCellSource",
                    "Atmosphere",
                    "Source",
                    "Software",
                ],
                "examples": [{"value": "https://github.com/echemdb/svgdigitizer"}],
            }
        },
    )


class DataField(ConfiguredBaseModel):
    """
    Description of a data field (column) compatible with frictionless table-schema and extended with echemdb-specific properties for physical quantities.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/figure_description"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    name: str = Field(
        default=...,
        description="""Name of the data field. Use single letters for specific systems. Otherwise use descriptive names like 't_rel', 'E_WE', or 'j_WE'.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Process",
                    "Electrode",
                    "Component",
                    "Part",
                    "PartComponent",
                    "Instrumentation",
                    "Software",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "E_WE"}],
            }
        },
    )
    type: Optional[str] = Field(
        default=None,
        description="""Data type of the field (string, number, integer, boolean, object, array, date, time, datetime, year, duration, geopoint, geojson, any).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Uncertainty",
                    "Electrode",
                    "Shape",
                    "Component",
                    "Part",
                    "Electrolyte",
                    "ElectrochemicalCell",
                    "Atmosphere",
                    "System",
                    "Instrumentation",
                    "FigureDescription",
                    "DataField",
                ],
                "examples": [
                    {"value": "number"},
                    {"value": "string"},
                    {"value": "integer"},
                ],
            }
        },
    )
    format: Optional[str] = Field(
        default=None,
        description="""Format specification for the field type (default, email, uri, binary, uuid for strings; default for numbers).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["DataField"],
                "examples": [{"value": "default"}],
            }
        },
    )
    title: Optional[str] = Field(
        default=None,
        description="""A human-readable title for this field.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["DataField"],
                "examples": [{"value": "Electrode Potential"}],
            }
        },
    )
    description: Optional[str] = Field(
        default=None,
        description="""A description of that field.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Shape",
                    "Part",
                    "PartComponent",
                    "ElectrolyteContainer",
                    "Atmosphere",
                    "Control",
                    "Experimental",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [
                    {
                        "value": "The potential measured between the working electrode "
                        "and reference electrode."
                    }
                ],
            }
        },
    )
    dimension: Optional[str] = Field(
        default=None,
        description="""Physical dimension of the field (e.g., 'time', 'potential', 'current density').""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["DataField"],
                "examples": [
                    {"value": "potential"},
                    {"value": "time"},
                    {"value": "current density"},
                ],
            }
        },
    )
    unit: Optional[str] = Field(
        default=None,
        description="""Unit of measurement for this field (SI or conventional electrochemical units), following astropy's string unit notation.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "V"}, {"value": "mA / cm2"}, {"value": "s"}],
            }
        },
    )
    reference: Optional[str] = Field(
        default=None,
        description="""Reference electrode or reference point for this measurement (electrochemistry-specific).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["DataField", "FieldUnit"],
                "examples": [{"value": "RHE"}, {"value": "Ag/AgCl"}, {"value": "SCE"}],
            }
        },
    )
    orientation: Optional[FieldOrientation] = Field(
        default=None,
        description="""Axis orientation in plots (horizontal for x-axis, vertical for y-axis).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["DataField"],
                "examples": [{"value": "horizontal"}, {"value": "vertical"}],
            }
        },
    )


class DataDescription(ConfiguredBaseModel):
    """
    Description of the raw data file format, including CSV dialect, field mapping from original headers to standardized names, and units for each field.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/data_description"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    dialect: Optional[Dialect] = Field(
        default=None,
        description="""CSV dialect specification describing the format of the source data file.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["DataDescription"]}},
    )
    fieldUnits: Optional[list[FieldUnit]] = Field(
        default=None,
        description="""List of fields with their units and optional reference electrodes. Describes the physical units of each data column after mapping.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["DataDescription"]}},
    )


class Dialect(ConfiguredBaseModel):
    """
    CSV dialect specification describing the format of the source data file.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/data_description"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    delimiter: Optional[str] = Field(
        default=None,
        description="""Column delimiter character used in the data file.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Dialect"],
                "examples": [{"value": ","}, {"value": ";"}, {"value": "\\t"}],
            }
        },
    )
    candidateDelimiters: Optional[list[str]] = Field(
        default=None,
        description="""Optional list of candidate delimiters used when trying to infer the file dialect.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Dialect"],
                "examples": [{"value": ","}, {"value": ";"}, {"value": "\\t"}],
            }
        },
    )
    decimal: Optional[str] = Field(
        default=None,
        description="""Character used as decimal separator.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Dialect"],
                "examples": [{"value": "."}, {"value": ","}],
            }
        },
    )
    encoding: Optional[str] = Field(
        default=None,
        description="""Character encoding of the data file.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["Dialect"],
                "examples": [{"value": "utf-8"}, {"value": "latin-1"}],
            }
        },
    )
    headerLines: Optional[int] = Field(
        default=None,
        description="""Number of header lines to skip before the column headers.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["Dialect"], "examples": [{"value": "5"}]}
        },
    )
    columnHeaderLines: Optional[int] = Field(
        default=None,
        description="""Number of lines that make up the column headers. If more than one, header parts are joined with ' / '.""",
        json_schema_extra={
            "linkml_meta": {"domain_of": ["Dialect"], "examples": [{"value": "2"}]}
        },
    )


class FieldUnit(ConfiguredBaseModel):
    """
    Unit specification for a data field, following astropy's string unit notation.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {"from_schema": "https://echemdb.github.io/metadata-schema/data_description"}
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    name: str = Field(
        default=...,
        description="""Standardized name of the data field (after mapping).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Process",
                    "Electrode",
                    "Component",
                    "Part",
                    "PartComponent",
                    "Instrumentation",
                    "Software",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "E"}, {"value": "j"}, {"value": "t"}],
            }
        },
    )
    unit: str = Field(
        default=...,
        description="""Unit of measurement for this field, using astropy's string representation.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [{"value": "V"}, {"value": "mA / cm2"}, {"value": "s"}],
            }
        },
    )
    reference: Optional[str] = Field(
        default=None,
        description="""Reference electrode or reference point for this field (electrochemistry-specific).""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["DataField", "FieldUnit"],
                "examples": [{"value": "RHE"}, {"value": "Ag/AgCl"}, {"value": "SCE"}],
            }
        },
    )
    description: Optional[str] = Field(
        default=None,
        description="""Optional detailed description of the field and its physical meaning.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Shape",
                    "Part",
                    "PartComponent",
                    "ElectrolyteContainer",
                    "Atmosphere",
                    "Control",
                    "Experimental",
                    "DataField",
                    "FieldUnit",
                ],
                "examples": [
                    {
                        "value": "Electrode potential vs. reversible hydrogen "
                        "electrode"
                    }
                ],
            }
        },
    )


class SourceData(ConfiguredBaseModel):
    """
    Metadata schema for source data files in echemdb, combining system description, curation, source provenance, experimental details, figure description, and data format description.
    """

    linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta(
        {
            "from_schema": "https://echemdb.github.io/metadata-schema/source_data",
            "tree_root": True,
        }
    )

    comment: Optional[str] = Field(
        default=None,
        description="""Notes of the curator about the metadata of this object, such as open points, information that the source leaves unclear, or assumptions made during curation. It does not describe the object itself.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Curation",
                    "Process",
                    "Quantity",
                    "Uncertainty",
                    "Purity",
                    "PreparationProcedure",
                    "Electrode",
                    "ElectrodeSource",
                    "Shape",
                    "Component",
                    "ComponentSource",
                    "Part",
                    "PartComponent",
                    "PartComponentSource",
                    "Electrolyte",
                    "ElectrolyteContainer",
                    "ElectrochemicalCell",
                    "ElectrochemicalCellSource",
                    "ChemicalIdentifiers",
                    "Atmosphere",
                    "System",
                    "Source",
                    "Instrumentation",
                    "OperationParameters",
                    "Control",
                    "ControlledOperation",
                    "MassTransport",
                    "Experimental",
                    "FigureDescription",
                    "Software",
                    "DataField",
                    "DataDescription",
                    "Dialect",
                    "FieldUnit",
                    "SourceData",
                ],
                "examples": [
                    {
                        "value": "The paper also describes procedure (ii). It does not "
                        "say which one was used for this curve."
                    },
                    {
                        "value": "The supplier is only given for the Pt(111) crystal. "
                        "It is assumed that the Ni(111) crystal is from the "
                        "same supplier."
                    },
                ],
            }
        },
    )
    echemdbSchemaVersion: Optional[str] = Field(
        default=None,
        description="""Version of the echemdb metadata schema this data conforms to.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": ["SourceData"],
                "examples": [{"value": "0.10.0"}],
            }
        },
    )
    curation: Curation = Field(
        default=...,
        description="""Details on the curation process of the data.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["SourceData"]}},
    )
    system: System = Field(
        default=...,
        description="""Description of the experimental system.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["SourceData"]}},
    )
    source: Source = Field(
        default=...,
        description="""Information about the source publication or dataset.""",
        json_schema_extra={
            "linkml_meta": {
                "domain_of": [
                    "Electrode",
                    "Component",
                    "PartComponent",
                    "ElectrochemicalCell",
                    "SourceData",
                ]
            }
        },
    )
    experimental: Experimental = Field(
        default=...,
        description="""Details about the experimental setup.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["SourceData"]}},
    )
    figureDescription: FigureDescription = Field(
        default=...,
        description="""Description of the data to a figure or plot.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["SourceData"]}},
    )
    dataDescription: DataDescription = Field(
        default=...,
        description="""Description of the raw data file format.""",
        json_schema_extra={"linkml_meta": {"domain_of": ["SourceData"]}},
    )


# Model rebuild
# see https://pydantic-docs.helpmanual.io/usage/models/#rebuilding-a-model
Curation.model_rebuild()
Process.model_rebuild()
Quantity.model_rebuild()
Uncertainty.model_rebuild()
Purity.model_rebuild()
PreparationProcedure.model_rebuild()
Electrode.model_rebuild()
ElectrodeSource.model_rebuild()
Shape.model_rebuild()
Component.model_rebuild()
ComponentSource.model_rebuild()
Part.model_rebuild()
PartComponent.model_rebuild()
PartComponentSource.model_rebuild()
Electrolyte.model_rebuild()
ElectrolyteContainer.model_rebuild()
ElectrochemicalCell.model_rebuild()
ElectrochemicalCellSource.model_rebuild()
ChemicalIdentifiers.model_rebuild()
Atmosphere.model_rebuild()
System.model_rebuild()
Source.model_rebuild()
Instrumentation.model_rebuild()
OperationParameters.model_rebuild()
Control.model_rebuild()
ControlledQuantity.model_rebuild()
ControlledOperation.model_rebuild()
MassTransport.model_rebuild()
Rotation.model_rebuild()
Flow.model_rebuild()
Stirring.model_rebuild()
Ultrasound.model_rebuild()
Experimental.model_rebuild()
FigureDescription.model_rebuild()
Software.model_rebuild()
DataField.model_rebuild()
DataDescription.model_rebuild()
Dialect.model_rebuild()
FieldUnit.model_rebuild()
SourceData.model_rebuild()
