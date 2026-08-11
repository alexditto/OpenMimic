"""
Assembles a complete OpenAPI 3.1 document out of operations (built by
operation_building) and security scheme definitions.

None of these functions mutate their input document -- each returns a new
dict, leaving the caller's copy untouched. That matters once a Django view
starts building a document incrementally across a request/response cycle:
nothing here can accidentally corrupt state the caller is still holding a
reference to.

Framework-independent, same as the rest of this package -- no Django
imports.
"""

_VALID_METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}
_VALID_API_KEY_LOCATIONS = {"header", "query", "cookie"}


def build_document(title, version, description=None):
    info = {"title": title, "version": version}
    if description is not None:
        info["description"] = description
    return {"openapi": "3.1.0", "info": info, "paths": {}}


def add_operation(document, method, path, operation):
    method = method.lower()
    if method not in _VALID_METHODS:
        raise ValueError(f"Unsupported HTTP method: {method!r}")

    paths = dict(document.get("paths", {}))
    path_item = dict(paths.get(path, {}))
    if method in path_item:
        raise ValueError(f"{method.upper()} {path} is already defined in this document")

    path_item[method] = operation
    paths[path] = path_item

    return {**document, "paths": paths}


def add_security_scheme(document, name, scheme):
    components = dict(document.get("components", {}))
    security_schemes = dict(components.get("securitySchemes", {}))
    if name in security_schemes:
        raise ValueError(f"Security scheme {name!r} is already defined in this document")

    security_schemes[name] = scheme
    components["securitySchemes"] = security_schemes

    return {**document, "components": components}


def build_bearer_security_scheme(bearer_format=None):
    scheme = {"type": "http", "scheme": "bearer"}
    if bearer_format is not None:
        scheme["bearerFormat"] = bearer_format
    return scheme


def build_api_key_security_scheme(name, location="header"):
    if location not in _VALID_API_KEY_LOCATIONS:
        raise ValueError(f"Unsupported API key location: {location!r}")
    return {"type": "apiKey", "name": name, "in": location}
