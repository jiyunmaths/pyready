"""Python translation of AbstractRD from the Ready project.

This module provides a base class mirroring a subset of the C++
``AbstractRD`` interface.  The goal is to offer a lightweight
implementation that can be used from Python for experiments and tests.
It intentionally leaves many methods unimplemented; derived classes
should provide domain specific behaviour.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional
import xml.etree.ElementTree as ET

# ---------------------------------------------------------------------------
# Constants mirroring VTK type identifiers.  The actual numeric values are
# not critical for the Python version but are kept for familiarity.
VTK_FLOAT = 10
VTK_DOUBLE = 11


class Accuracy(Enum):
    """Accuracy options for simulation steps."""

    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class TNeighborhood(Enum):
    """Neighborhood specifications."""

    VERTEX_NEIGHBORS = "vertex"
    EDGE_NEIGHBORS = "edge"
    FACE_NEIGHBORS = "face"
 
 
@dataclass
class Parameter:
    """Simple name/value parameter pair."""

    name: str
    value: float
 
 
@dataclass
class PaintAction:
    """Undo information for painting operations."""

    iChemical: int
    iCell: int
    val: float
    done: bool = True
    last_of_group: bool = False
    
    
class AbstractRD:
    """Abstract base class for reaction–diffusion systems.

    This class mirrors the C++ ``AbstractRD`` interface but in a Pythonic
    form.  Only the logic that does not depend on VTK or OpenCL is
    implemented here.
    """

    ready_format_version = 6

    def __init__(self, data_type: int) -> None:
        # flags and counters
        self.use_local_memory = False
        self.timesteps_taken = 0
        self.need_reload_formula = True
        self.is_modified = False
        self.wrap = True
        self.neighborhood_type = TNeighborhood.VERTEX_NEIGHBORS
        self.x_spacing_proportion = 0.05
        self.y_spacing_proportion = 0.1
        self.accuracy = Accuracy.MEDIUM

        # data type setup
        self.data_type: int
        self.data_type_size: int
        self.data_type_string: str
        self.data_type_suffix: str
        self.InternalSetDataType(data_type)

        # basic metadata
        self.rule_name = ""
        self.description = ""
        self.n_chemicals = 0
        self.initial_pattern_generator = None  # placeholder
        self.parameters: List[Parameter] = []
        self.formula = ""
        self.filename = ""

        self.undo_stack: List[PaintAction] = []

        self.canonical_neighborhood_type_identifiers = {
            TNeighborhood.VERTEX_NEIGHBORS: "vertex",
            TNeighborhood.EDGE_NEIGHBORS: "edge",
            TNeighborhood.FACE_NEIGHBORS: "face",
        }
        self.recognized_neighborhood_type_identifiers = {
            v: k for k, v in self.canonical_neighborhood_type_identifiers.items()
        }

    # ------------------------------------------------------------------
    # Basic setters / getters
    def SetFormula(self, s: str) -> None:
        s = s.rstrip()
        if s != self.formula:
            self.need_reload_formula = True
        self.formula = s
        self.is_modified = True

    def SetRuleName(self, s: str) -> None:
        self.rule_name = s
        self.is_modified = True

    def SetDescription(self, s: str) -> None:
        self.description = s
        self.is_modified = True

    def GetRuleName(self) -> str:
        return self.rule_name

    def GetDescription(self) -> str:
        return self.description

    # ------------------------------------------------------------------
    # Parameter handling
    def GetNumberOfParameters(self) -> int:
        return len(self.parameters)

    def GetParameterName(self, i_param: int) -> str:
        return self.parameters[i_param].name

    def GetParameterValue(self, i_param: int) -> float:
        return self.parameters[i_param].value

    def GetParameterValueByName(self, name: str) -> float:
        for parameter in self.parameters:
            if parameter.name == name:
                return parameter.value
        raise ValueError(f"Parameter name not found: {name}")

    def AddParameter(self, name: str, val: float) -> None:
        self.parameters.append(Parameter(name, val))
        self.is_modified = True

    def DeleteParameter(self, i_param: int) -> None:
        del self.parameters[i_param]
        self.is_modified = True

    def DeleteAllParameters(self) -> None:
        self.parameters.clear()
        self.is_modified = True

    def SetParameterName(self, i_param: int, s: str) -> None:
        self.parameters[i_param].name = s
        self.is_modified = True

    def SetParameterValue(self, i_param: int, val: float) -> None:
        self.parameters[i_param].value = val
        self.is_modified = True

    def IsParameter(self, name: str) -> bool:
        return any(param.name == name for param in self.parameters)

    # ------------------------------------------------------------------
    def SetModified(self, m: bool) -> None:
        self.is_modified = m

    def SetFilename(self, s: str) -> None:
        self.filename = s

    # ------------------------------------------------------------------
    # Undo/redo support
    def CanUndo(self) -> bool:
        return bool(self.undo_stack) and self.undo_stack[0].done

    def CanRedo(self) -> bool:
        return bool(self.undo_stack) and not self.undo_stack[-1].done

    def SetUndoPoint(self) -> None:
        if self.undo_stack:
            self.undo_stack[-1].last_of_group = True

    def Undo(self) -> None:
        if not self.CanUndo():
            raise RuntimeError("Attempt to undo when undo not possible")
        # find last done paint action
        idx = next(i for i, a in reversed(list(enumerate(self.undo_stack))) if a.done)
        while True:
            self.FlipPaintAction(self.undo_stack[idx])
            idx -= 1
            if idx < 0 or self.undo_stack[idx].last_of_group:
                break

    def Redo(self) -> None:
        if not self.CanRedo():
            raise RuntimeError("Attempt to redo when redo not possible")
        idx = next(i for i, a in enumerate(self.undo_stack) if not a.done)
        while True:
            self.FlipPaintAction(self.undo_stack[idx])
            if self.undo_stack[idx].last_of_group:
                break
            idx += 1

    def StorePaintAction(self, i_chemical: int, i_cell: int, old_val: float) -> None:
        while self.undo_stack and not self.undo_stack[-1].done:
            self.undo_stack.pop()
        self.undo_stack.append(PaintAction(i_chemical, i_cell, old_val))

    # ------------------------------------------------------------------
    # XML handling
    def InitializeFromXML(self, rd: ET.Element) -> bool:
        format_version = int(rd.get("format_version", self.ready_format_version))
        warn_to_update = format_version > self.ready_format_version

        rule = rd.find("rule")
        if rule is None:
            raise ValueError("rule node not found in file")

        self.SetRuleName(rule.get("name", ""))
        wrap_attr = rule.get("wrap")
        self.wrap = True if wrap_attr is None else wrap_attr == "1"

        n_type = rule.get("neighborhood_type", "vertex")
        if n_type not in self.recognized_neighborhood_type_identifiers:
            raise ValueError("Unrecognized neighborhood_type")
        self.neighborhood_type = self.recognized_neighborhood_type_identifiers[n_type]

        self.DeleteAllParameters()
        for param in rule.findall("param"):
            name = param.get("name")
            if name is None:
                raise ValueError("parameter name not found")
            value = float(param.text or 0)
            self.AddParameter(name.strip(), value)

        description_node = rd.find("description")
        self.SetDescription(description_node.text.strip() if description_node is not None else "")

        # initial pattern generator is skipped in python translation
        return warn_to_update

    def GetAsXML(self, generate_initial_pattern_when_loading: bool) -> ET.Element:
        rd = ET.Element("RD", format_version=str(self.ready_format_version))

        desc = ET.SubElement(rd, "description")
        desc.text = self.GetDescription()

        rule = ET.SubElement(rd, "rule", name=self.GetRuleName())
        rule.set("type", self.GetRuleType())
        if self.HasEditableWrapOption():
            rule.set("wrap", "1" if self.GetWrap() else "0")
        rule.set(
            "neighborhood_type",
            self.canonical_neighborhood_type_identifiers[self.neighborhood_type],
        )
        for param in self.parameters:
            p = ET.SubElement(rule, "param", name=param.name)
            p.text = str(param.value)

        # initial_pattern_generator omitted
        return rd

    # ------------------------------------------------------------------
    def GetNeighborhoodType(self) -> str:
        return self.canonical_neighborhood_type_identifiers[self.neighborhood_type]

    def GetDataType(self) -> int:
        return self.data_type

    def SetDataType(self, type_: int) -> None:
        self.InternalSetDataType(type_)
        # In C++ the storage is reallocated; here we simply reset counters.
        self.n_chemicals = 0
        self.GenerateInitialPattern()

    # ------------------------------------------------------------------
    # Virtual methods that derived classes must implement
    def Update(self, n_steps: int) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def SetNumberOfChemicals(self, n: int, reallocate_storage: bool = False) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def HasEditableFormula(self) -> bool:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetRuleType(self) -> str:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetFileExtension(self) -> str:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetNumberOfCells(self) -> int:  # pragma: no cover - interface stub
        raise NotImplementedError

    def SaveFile(self, filename: str, render_settings, generate_initial_pattern_when_loading: bool) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GenerateInitialPattern(self) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def BlankImage(self, value: float = 0.0) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def InitializeRenderPipeline(self, renderer, render_settings) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def SaveStartingPattern(self) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def RestoreStartingPattern(self) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetX(self) -> float:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetY(self) -> float:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetZ(self) -> float:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetBlockSizeX(self) -> int:  # pragma: no cover - interface stub
        return 1

    def GetBlockSizeY(self) -> int:  # pragma: no cover - interface stub
        return 1

    def GetBlockSizeZ(self) -> int:  # pragma: no cover - interface stub
        return 1

    def SetBlockSizeX(self, n: int) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def SetBlockSizeY(self, n: int) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def SetBlockSizeZ(self, n: int) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def HasEditableBlockSize(self) -> bool:  # pragma: no cover - interface stub
        return False

    def HasEditableWrapOption(self) -> bool:  # pragma: no cover - interface stub
        return False

    def SetWrap(self, w: bool) -> None:  # pragma: no cover - interface stub
        self.wrap = w

    def HasEditableAccuracyOption(self) -> bool:  # pragma: no cover - interface stub
        return False

    def SetAccuracy(self, acc: Accuracy) -> None:  # pragma: no cover - interface stub
        self.accuracy = acc

    def GetAsMesh(self, out, render_settings) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetAs2DImage(self, out, render_settings) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def SetFrom2DImage(self, i_chemical: int, im) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def Is2DImageAvailable(self) -> bool:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetArenaDimensionality(self) -> int:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetValue(self, x: float, y: float, z: float, render_settings) -> float:  # pragma: no cover - interface stub
        raise NotImplementedError

    def SetValue(self, x: float, y: float, z: float, val: float, render_settings) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def SetValuesInRadius(self, x: float, y: float, z: float, r: float, val: float, render_settings) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def HasEditableDataType(self) -> bool:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetMemorySize(self) -> int:  # pragma: no cover - interface stub
        raise NotImplementedError

    def GetData(self, i_chemical: int) -> List[float]:  # pragma: no cover - interface stub
        raise NotImplementedError

    def InternalUpdate(self, n_steps: int) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def AddPhasePlot(self, renderer, scaling: float, low: float, high: float, posX: float, posY: float, posZ: float, iChemX: int, iChemY: int, iChemZ: int) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    def FlipPaintAction(self, action: PaintAction) -> None:  # pragma: no cover - interface stub
        raise NotImplementedError

    # ------------------------------------------------------------------
    def InternalSetDataType(self, type_: int) -> None:
        if type_ == VTK_DOUBLE:
            self.data_type = VTK_DOUBLE
            self.data_type_size = 8
            self.data_type_string = "double"
            self.data_type_suffix = ""
        else:
            # default to float
            self.data_type = VTK_FLOAT
            self.data_type_size = 4
            self.data_type_string = "float"
            self.data_type_suffix = "f"
    