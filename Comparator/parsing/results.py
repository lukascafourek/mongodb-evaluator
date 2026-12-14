"""Read stored JSON/EJSON and live BSON rows into the same typed result model."""
from __future__ import annotations
from Comparator import strict_json
import json
import math
import re
from decimal import Decimal, DecimalException
from bson import json_util
from bson.errors import BSONError
from bson.codec_options import DatetimeConversion
from Comparator.values import Kind, ParsedResult, Value, child_pointer

class ResultParseError(ValueError):
    """Malformed transport or incompatible requested result shape."""

class ResultLimitError(ResultParseError):
    """A stored or live result exceeds the adapter's configured byte or row limit."""

_OPTIONS = json_util.JSONOptions(datetime_conversion=DatetimeConversion.DATETIME_MS)
_TAG_KINDS = {'$numberInt': Kind.INT32, '$numberLong': Kind.INT64, '$numberDouble': Kind.DOUBLE,
              '$numberDecimal': Kind.DECIMAL128, '$oid': Kind.OBJECT_ID, '$date': Kind.DATE}
_OTHER_TAGS = {'$binary', '$regularExpression', '$timestamp', '$minKey', '$maxKey',
               '$code', '$symbol', '$undefined', '$dbPointer'}
_INTEGER = re.compile(r'-?(?:0|[1-9][0-9]*)\Z')
_FLOAT = re.compile(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?\Z')

def parse_value(text: str, *, format: str = 'json', max_bytes: int = 4_000_000, max_depth: int = 100) -> Value:
    """Decode bounded JSON or EJSON into immutable, typed values."""
    if format not in ('json', 'ejson'):
        raise ValueError('format must be json or ejson')
    if max_depth < 1 or max_bytes < 1:
        raise ValueError('Parser limits must be positive')
    if not isinstance(text, str):
        raise TypeError('text must be str')
    try:
        if len(text.encode('utf-8')) > max_bytes:
            raise ResultLimitError('Result exceeds byte limit')
        # Decimal is used for all JSON numbers to avoid losing precision on large integers.
        raw = strict_json.loads(text, parse_int=Decimal, parse_float=Decimal)
        return _convert(raw, '', format, 0, max_depth)
    except ResultParseError:
        raise
    except (ValueError, TypeError, OverflowError, RecursionError, DecimalException, BSONError) as exc:
        raise ResultParseError(str(exc)) from exc

def _convert(raw, path, format, depth, limit, charge=None):
    """Recursively convert values while keeping paths and array occurrences."""
    if depth > limit:
        raise ResultLimitError('Result exceeds nesting limit')
    if charge is not None:
        value = _bson_node(raw, path, depth, limit, charge)
        if value is not None:
            return value
    if raw is None:
        return Value(Kind.NULL, None, path)
    if isinstance(raw, bool):
        return Value(Kind.BOOLEAN, raw, path)
    if isinstance(raw, Decimal):
        return Value(Kind.JSON_NUMBER, raw, path)
    if type(raw) in (int, float):  # Untagged numbers inside unsupported BSON payloads.
        return Value(Kind.JSON_NUMBER, Decimal(str(raw)), path)
    if isinstance(raw, str):
        return Value(Kind.STRING, raw, path)
    if isinstance(raw, list):
        return Value(Kind.ARRAY, tuple(_convert(v, child_pointer(path, i), format, depth + 1, limit, charge)
                                       for i, v in enumerate(raw)), path)
    # Handle objects, including EJSON wrappers and unsupported BSON tags.
    if format == 'ejson' and raw.keys() & _TAG_KINDS.keys():
        if len(raw) != 1:
            raise ResultParseError(f'Ambiguous EJSON wrapper at {path!r}')
        tag, payload = next(iter(raw.items()))
        return _tagged(tag, payload, path)
    if format == 'ejson' and raw.keys() & _OTHER_TAGS:
        # Preserve unsupported BSON tags without guessing their value or type.
        preserved = _convert(raw, path, 'json', depth, limit)
        return Value(Kind.UNSUPPORTED, preserved, path, False)
    return Value(Kind.DOCUMENT, tuple((key, _convert(
        value, child_pointer(path, key), format, depth + 1, limit, charge)) for key, value in raw.items()), path)

def _tagged(tag, payload, path):
    """Validate and decode a supported EJSON scalar wrapper."""
    if tag in ('$numberInt', '$numberLong'):
        if not isinstance(payload, str) or not _INTEGER.fullmatch(payload):
            raise ResultParseError(f'Invalid {tag} payload')
        number = int(payload)
        bits = 32 if tag == '$numberInt' else 64
        if not -(2 ** (bits - 1)) <= number < 2 ** (bits - 1):
            raise ResultParseError(f'{tag} outside signed {bits}-bit range')
    elif tag == '$numberDouble':
        if not isinstance(payload, str) or not (_FLOAT.fullmatch(payload)
                                                or payload in ('NaN', 'Infinity', '-Infinity')):
            raise ResultParseError('Invalid $numberDouble payload')
        if payload not in ('NaN', 'Infinity', '-Infinity') and not math.isfinite(float(payload)):
            raise ResultParseError('Finite Double literal overflows')
    elif tag in ('$numberDecimal', '$oid'):
        if not isinstance(payload, str):
            raise ResultParseError(f'{tag} requires a string')
    elif tag == '$date':
        if isinstance(payload, dict):
            if set(payload) != {'$numberLong'}:
                raise ResultParseError('Canonical date requires $numberLong')
            payload = _tagged('$numberLong', payload['$numberLong'], path).data
        elif not isinstance(payload, str):
            raise ResultParseError('Date requires an ISO string or canonical $numberLong')
    # Delegate final BSON payload validation to PyMongo.
    decoded = json_util.object_hook({tag: payload}, json_options=_OPTIONS)
    return _typed(tag, decoded, path)

def _typed(tag, decoded, path):
    """Normalize a decoded BSON scalar for both input paths."""
    kind = _TAG_KINDS[tag]
    if kind in (Kind.INT32, Kind.INT64, Kind.DATE):
        decoded = int(decoded)
    if kind == Kind.DECIMAL128:
        decoded = decoded.to_decimal()
    supported = not ((kind == Kind.DOUBLE and not math.isfinite(decoded))
                     or (kind == Kind.DECIMAL128 and not decoded.is_finite()))
    return Value(kind, decoded, path, supported)

def _bson_node(raw, path, depth, limit, charge):
    """Account for a live node and adapt BSON-specific values before shared traversal."""
    if isinstance(raw, (dict, list)):
        # Canonical EJSON uses ", " between items and ": " after keys.
        charge(2 + 2 * max(0, len(raw) - 1))
        if isinstance(raw, dict):
            for key in raw:
                charge(len(json.dumps(key)) + 2)
    else:
        encoded = json_util.default(raw, json_util.CANONICAL_JSON_OPTIONS)
        charge(len(json.dumps(encoded)))
        if isinstance(encoded, dict):
            tag = next(iter(encoded))
            if tag in _TAG_KINDS:
                if tag == "$date":
                    return Value(Kind.DATE, int(encoded[tag]["$numberLong"]), path)
                if tag == "$numberDecimal" and not raw.to_decimal().is_finite():
                    return _tagged(tag, encoded[tag], path)
                return _typed(tag, raw, path)
            return _convert(encoded, path, 'ejson', depth, limit)
    return None

def parse_bson_rows(cursor, *, distinct=False, max_bytes=4_000_000, max_rows=10_000, max_depth=100):
    """Read typed rows incrementally using the live cursor's canonical-EJSON byte budget."""
    remaining = max_bytes - 2  # Brackets around the result array.
    rows = []

    def charge(size):
        """Deduct canonical EJSON bytes from the remaining live-result budget."""
        nonlocal remaining
        remaining -= size
        if remaining < 0:
            raise ResultLimitError("Live result exceeds the evaluation limit")

    charge(0)
    for index, row in enumerate(cursor):
        if index >= max_rows:
            raise ResultLimitError("Live result exceeds the evaluation limit")
        charge(1)  # The live adapter has always counted one separator per row.
        try:
            value = _convert(row, child_pointer('', index), 'bson', 1, max_depth, charge)
        except ResultParseError:
            raise
        except (ValueError, TypeError, OverflowError, RecursionError, DecimalException, BSONError) as exc:
            raise ResultParseError(str(exc)) from exc
        if not distinct and value.kind != Kind.DOCUMENT:
            raise ResultParseError('Rows result requires an array of documents')
        rows.append(value)
    return ParsedResult('values' if distinct else 'rows', tuple(rows))

def parse_result(text: str, *, shape: str, format: str = 'json', **limits) -> ParsedResult:
    """Shape comes from a trusted adapter/API contract, never guessed from data."""
    if shape not in ('rows', 'document', 'scalar', 'values'):
        raise ValueError('shape must be rows, document, scalar or values')
    value = parse_value(text, format=format, **limits)
    if shape == 'values':
        if value.kind != Kind.ARRAY:
            raise ResultParseError('Distinct result requires an array')
        return ParsedResult(shape, value.data)
    if shape == 'scalar':
        if value.kind in (Kind.ARRAY, Kind.DOCUMENT):
            raise ResultParseError('Scalar wrapper normalization belongs to the adapter')
        return ParsedResult(shape, (), value)
    if shape == 'document':
        if value.kind == Kind.NULL:
            return ParsedResult(shape, ())
        if value.kind != Kind.DOCUMENT:
            raise ResultParseError('Document result requires an object or null')
        return ParsedResult(shape, (value,))
    if value.kind != Kind.ARRAY or any(v.kind != Kind.DOCUMENT for v in value.data):
        raise ResultParseError('Rows result requires an array of documents')
    return ParsedResult(shape, value.data)
