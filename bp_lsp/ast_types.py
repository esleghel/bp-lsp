"""AST node types for Android.bp (Blueprint) files."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Position:
    line: int  # 0-based
    col: int   # 0-based

    def __repr__(self) -> str:
        return f"{self.line + 1}:{self.col + 1}"


@dataclass
class Range:
    start: Position
    end: Position


@dataclass
class Comment:
    text: str
    range: Range
    is_line: bool = True  # True for //, False for /* */


# --- Values ---

@dataclass
class Value:
    """Base class for all value types."""
    range: Range | None = None


@dataclass
class StringValue(Value):
    value: str = ""


@dataclass
class IntValue(Value):
    value: int = 0


@dataclass
class BoolValue(Value):
    value: bool = False


@dataclass
class ListValue(Value):
    items: list[Value] = field(default_factory=list)


@dataclass
class MapValue(Value):
    properties: list[Property] = field(default_factory=list)


@dataclass
class SelectValue(Value):
    """select() expressions used in conditional properties."""
    conditions: str = ""


@dataclass
class OperatorValue(Value):
    """Binary operator expression (e.g., string + string)."""
    op: str = "+"
    left: Value | None = None
    right: Value | None = None


@dataclass
class IdentifierValue(Value):
    """Variable reference (e.g., some_defaults)."""
    name: str = ""


# --- Structure ---

@dataclass
class Property:
    name: str
    value: Value | None = None
    name_range: Range | None = None
    range: Range | None = None
    comment: Comment | None = None


@dataclass
class Module:
    type: str
    properties: list[Property] = field(default_factory=list)
    type_range: Range | None = None
    range: Range | None = None
    comment: Comment | None = None

    @property
    def name(self) -> str | None:
        for prop in self.properties:
            if prop.name == "name" and isinstance(prop.value, StringValue):
                return prop.value.value
        return None


@dataclass
class Assignment:
    """Top-level variable assignment: var = value or var += value."""
    name: str
    value: Value | None = None
    is_append: bool = False
    name_range: Range | None = None
    range: Range | None = None


@dataclass
class BpFile:
    path: str = ""
    modules: list[Module] = field(default_factory=list)
    assignments: list[Assignment] = field(default_factory=list)
    comments: list[Comment] = field(default_factory=list)
    errors: list[ParseError] = field(default_factory=list)


@dataclass
class ParseError:
    message: str
    range: Range | None = None
