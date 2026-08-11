"""
Merges JSON Schema dicts (as produced by schema_inference.infer_schema)
that describe multiple observations of the same value — e.g. the same
property across several submitted examples, or every element of one array.

Framework-independent, same as schema_inference — no Django imports.
"""
from collections import defaultdict


def merge_schemas(schemas):
    """
    Given a list of JSON Schema dicts describing separate observations of
    the same conceptual value, return one schema that accounts for all of
    them.

    - A property present with a consistent shape across every schema
      merges into that shape.
    - A property missing from at least one schema, or a value that's
      sometimes null, becomes optional/nullable in the result — this is
      where OpenAPI 3.1's "type": ["string", "null"] union comes from
      (3.1 dropped the old OpenAPI 3.0 `nullable: true` flag in favor of
      plain JSON Schema type unions).
    - Two genuinely different non-null shapes for the same value (e.g.
      sometimes a string, sometimes an object) are recorded as a bare type
      union with no structural merge — reconciling those with `oneOf` is
      out of scope for now.
    """
    if not schemas:
        raise ValueError("merge_schemas() requires at least one schema")
    if len(schemas) == 1:
        return schemas[0]

    types = set()
    for schema in schemas:
        types |= _types_of(schema)

    non_null_types = types - {"null"}
    if not non_null_types:
        return {"type": "null"}

    if len(non_null_types) > 1:
        return {"type": _sorted_types(types)}

    single_type = next(iter(non_null_types))
    substantive = [s for s in schemas if single_type in _types_of(s)]

    if single_type == "object":
        merged = _merge_objects(substantive)
    elif single_type == "array":
        merged = _merge_arrays(substantive)
    elif single_type == "string":
        merged = _merge_strings(substantive)
    else:
        merged = {}

    merged["type"] = _sorted_types(types) if "null" in types else single_type
    return merged


def _types_of(schema):
    schema_type = schema.get("type")
    return set(schema_type) if isinstance(schema_type, list) else {schema_type}


def _sorted_types(types):
    ordered = sorted(types - {"null"})
    if "null" in types:
        ordered.append("null")
    return ordered


def _merge_strings(schemas):
    # None is a legitimate member of this set — it means "this observation
    # didn't look like any known format". Format is only kept when every
    # observation agrees, missing or not.
    formats = {schema.get("format") for schema in schemas}
    if len(formats) == 1:
        fmt = next(iter(formats))
        return {"format": fmt} if fmt is not None else {}
    return {}


def _merge_objects(schemas):
    grouped = defaultdict(list)
    for schema in schemas:
        for key, value_schema in schema.get("properties", {}).items():
            grouped[key].append(value_schema)

    properties = {key: merge_schemas(value_schemas) for key, value_schemas in grouped.items()}

    required = {
        key
        for key in grouped
        if all(key in schema.get("required", []) for schema in schemas)
    }

    merged = {"properties": properties}
    if required:
        merged["required"] = sorted(required)
    return merged


def _merge_arrays(schemas):
    # {} (unknown, from an empty array) is falsy, so it's skipped here —
    # an empty array contributes no information about item shape.
    item_schemas = [schema["items"] for schema in schemas if schema.get("items")]
    if not item_schemas:
        return {"items": {}}
    return {"items": merge_schemas(item_schemas)}
