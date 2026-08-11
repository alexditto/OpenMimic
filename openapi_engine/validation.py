"""
Validates an assembled OpenAPI 3.1 document.

The OpenAPI 3.1 spec runs hundreds of pages, so rather than hand-write a
validator, this wraps `openapi-spec-validator` -- an established
third-party JSON Schema-based validator -- behind a small function that
returns plain strings instead of leaking that library's exception types
across this package's boundary. If the underlying library ever gets
swapped out, only this module needs to change.
"""
from openapi_spec_validator import OpenAPIV31SpecValidator


def validate_document(document):
    """
    Return a list of human-readable error messages, one per problem found.
    An empty list means the document is a valid OpenAPI 3.1 document.

    Unlike the library's own `validate()` function (which raises on the
    first error it finds), this collects every error so a developer can
    see everything wrong with their document in one pass.
    """
    errors = OpenAPIV31SpecValidator(document).iter_errors()
    return [_format_error(error) for error in errors]


def _format_error(error):
    if error.path:
        location = " -> ".join(str(segment) for segment in error.path)
        return f"{location}: {error.message}"
    return error.message
