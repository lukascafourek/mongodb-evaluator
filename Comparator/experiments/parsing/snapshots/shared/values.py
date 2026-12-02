"""Typed document values shared by result adapters and comparison rules."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Any

class Kind(str, Enum):
    """Types preserved by the parser, including unknown BSON types."""
    DOCUMENT = 'document'
    ARRAY = 'array'
    STRING = 'string'
    BOOLEAN = 'boolean'
    NULL = 'null'
    MISSING = 'missing'
    JSON_NUMBER = 'json_number' # JSON number without claiming a BSON type.
    INT32 = 'int'
    INT64 = 'long'
    DOUBLE = 'double'
    DECIMAL128 = 'decimal'
    OBJECT_ID = 'objectId'
    DATE = 'date'
    UNSUPPORTED = 'unsupported'

@dataclass(frozen=True)
class Value:
    """An immutable typed value with its location in the input."""
    kind: Kind
    data: Any
    pointer: str    # JSON Pointer to the value's location in the input, or '' for the root.
    supported: bool = True

    def field(self, name: str) -> Value:
        """Return a field value or a MISSING marker with its expected path."""
        if self.kind != Kind.DOCUMENT:
            raise TypeError('field() requires a document')
        for key, value in self.data:
            if key == name:
                return value
        return Value(Kind.MISSING, None, child_pointer(self.pointer, name))

def child_pointer(parent: str, part: str | int) -> str:
    """Append a properly escaped JSON Pointer segment."""
    return parent + '/' + str(part).replace('~', '~0').replace('/', '~1')

@dataclass(frozen=True)
class ParsedResult:
    """A result containing document occurrences or a single scalar."""
    shape: str
    occurrences: tuple[Value, ...]
    # Scalar is None for a document result, or a single Value for a scalar result.
    scalar: Value | None = None
