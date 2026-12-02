"""Shared JSON transport checks for configuration, result data and grade reports."""
import json

def _unique(pairs):
    """Retain insertion order and reject a duplicate before dict construction hides it."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key!r}")
        result[key] = value
    return result

def _reject_constant(value):
    """Reject the nonstandard NaN and Infinity tokens accepted by the default decoder."""
    raise ValueError(f"Non-JSON numeric constant: {value}")

def loads(text, *, parse_int=int, parse_float=float):
    """Decode strict JSON with the numeric representation chosen by its consumer."""
    return json.loads(text, parse_int=parse_int, parse_float=parse_float,
                      object_pairs_hook=_unique, parse_constant=_reject_constant)
