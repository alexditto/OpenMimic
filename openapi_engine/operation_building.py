"""
Builds OpenAPI 3.1 Operation Objects -- and their component pieces:
parameters, request bodies, responses -- from developer-supplied examples
and metadata.

An Operation Object describes what an endpoint's contract looks like; it
has no method or path of its own. Those only matter once an operation is
filed into a document's `paths` map, which is document assembly's job
(next stage), not this module's.

Framework-independent, same as the rest of this package -- no Django
imports.
"""
from openapi_engine.schema_inference import infer_schema

_VALID_PARAMETER_LOCATIONS = {"path", "query", "header"}


def build_parameter(name, location, example=None, required=None):
    if location not in _VALID_PARAMETER_LOCATIONS:
        raise ValueError(f"Unsupported parameter location: {location!r}")

    if location == "path":
        # Mandated by the OpenAPI spec: a path parameter is always
        # required, since the route can't resolve without it.
        required = True
    elif required is None:
        required = False

    parameter = {"name": name, "in": location, "required": required}
    if example is not None:
        parameter["schema"] = infer_schema(example)
    return parameter


def build_request_body(example, required=True, content_type="application/json"):
    return {
        "required": required,
        "content": {content_type: {"schema": infer_schema(example)}},
    }


def build_response(description, example=None, content_type="application/json"):
    response = {"description": description}
    if example is not None:
        response["content"] = {content_type: {"schema": infer_schema(example)}}
    return response


def build_operation(
    summary,
    responses,
    description=None,
    parameters=None,
    request_body=None,
    security_schemes=None,
):
    if not responses:
        raise ValueError("An operation requires at least one response")

    operation = {"summary": summary, "responses": responses}
    if description is not None:
        operation["description"] = description
    if parameters:
        operation["parameters"] = parameters
    if request_body is not None:
        operation["requestBody"] = request_body
    if security_schemes:
        operation["security"] = [{name: []} for name in security_schemes]
    return operation
