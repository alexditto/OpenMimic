"""
Infers JSON Schema (OpenAPI 3.1 / JSON Schema draft 2020-12 flavored) schemas
from example Python values that came from `json.loads(...)`.

This module has no Django dependency and must stay that way — it's the
framework-independent domain layer described in README.md's
"Technical Structure" section.
"""
import json
import re

from dateutil import parser as date_parser

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Gate dateutil's parsing behind a shape check first: dateutil.parser.parse
# is deliberately fuzzy (it fills in missing pieces like the current year)
# and will happily "parse" plain words such as "August" or "Alexis" as
# dates. Requiring an ISO-8601-shaped prefix before we even try to parse
# keeps format detection from firing on ordinary strings.
ISO_DATE_TIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}")


def infer_schema(value):
    """Return a JSON Schema dict describing the shape of a decoded JSON value."""
    if value is None:
        return {"type": "null"}
    if isinstance(value, bool):
        # Must be checked before int: bool is a subclass of int in Python.
        return {"type": "boolean"}
    if isinstance(value, int):
        return {"type": "integer"}
    if isinstance(value, float):
        return {"type": "number"}
    if isinstance(value, str):
        return _infer_string_schema(value)
    if isinstance(value, list):
        return _infer_array_schema(value)
    if isinstance(value, dict):
        return _infer_object_schema(value)
    raise TypeError(f"Cannot infer a schema for value of type {type(value)!r}")


def _infer_string_schema(value):
    schema = {"type": "string"}
    if EMAIL_RE.match(value):
        schema["format"] = "email"
    elif _looks_like_date_time(value):
        schema["format"] = "date-time"
    return schema


def _looks_like_date_time(value):
    if not ISO_DATE_TIME_RE.match(value):
        return False
    try:
        date_parser.parse(value)
        return True
    except (ValueError, OverflowError):
        return False


def _infer_object_schema(value):
    properties = {key: infer_schema(item) for key, item in value.items()}
    schema = {"type": "object", "properties": properties}
    if properties:
        # A single example only proves a key is possible, not optional, so
        # every observed key is treated as required for now. A human
        # reviews and loosens this later (see README's "Core Generation
        # Process") — we're not building that review step yet.
        schema["required"] = list(properties.keys())
    return schema


def _infer_array_schema(value):
    if not value:
        return {"type": "array", "items": {}}
    # First pass: infer `items` from the first element only. Reconciling
    # schemas across every element of a heterogeneous array is schema
    # *merging*'s job, which we build next.
    return {"type": "array", "items": infer_schema(value[0])}


if __name__ == "__main__":
    example = json.loads(
        '{"name": "Alice", "email": "test@test.com", "age": 30, '
        '"is_active": true, "created_at": "2024-01-15T10:30:00Z", '
        '"tags": ["tag1", "tag2"], "address": {"street": {"short": '
        '"123 Main st.", "long": "123 Main street"}, "city": "Anytown"}, '
        '"achievements": null}'
    )
    print(json.dumps(infer_schema(example), indent=2))
