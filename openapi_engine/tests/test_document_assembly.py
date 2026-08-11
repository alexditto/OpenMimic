import unittest

from openapi_engine.document_assembly import (
    add_operation,
    add_security_scheme,
    build_api_key_security_scheme,
    build_bearer_security_scheme,
    build_document,
)
from openapi_engine.operation_building import build_operation, build_response


class BuildDocumentTests(unittest.TestCase):
    def test_builds_minimal_document(self):
        document = build_document("OpenMimic API", "1.0.0")
        self.assertEqual(
            document,
            {
                "openapi": "3.1.0",
                "info": {"title": "OpenMimic API", "version": "1.0.0"},
                "paths": {},
            },
        )

    def test_includes_description_when_given(self):
        document = build_document("OpenMimic API", "1.0.0", description="Docs for OpenMimic.")
        self.assertEqual(document["info"]["description"], "Docs for OpenMimic.")


class AddOperationTests(unittest.TestCase):
    def setUp(self):
        self.document = build_document("OpenMimic API", "1.0.0")
        self.operation = build_operation(
            summary="Create a customer",
            responses={"201": build_response("Customer created")},
        )

    def test_adds_operation_under_method_and_path(self):
        result = add_operation(self.document, "post", "/customers", self.operation)
        self.assertEqual(result["paths"]["/customers"]["post"], self.operation)

    def test_lowercases_method(self):
        result = add_operation(self.document, "POST", "/customers", self.operation)
        self.assertIn("post", result["paths"]["/customers"])

    def test_does_not_mutate_the_original_document(self):
        add_operation(self.document, "post", "/customers", self.operation)
        self.assertEqual(self.document["paths"], {})

    def test_two_methods_can_share_one_path(self):
        get_operation = build_operation(
            summary="Get a customer",
            responses={"200": build_response("A customer")},
        )
        with_post = add_operation(self.document, "post", "/customers", self.operation)
        with_both = add_operation(with_post, "get", "/customers", get_operation)
        self.assertEqual(set(with_both["paths"]["/customers"].keys()), {"post", "get"})

    def test_rejects_duplicate_method_and_path(self):
        with_post = add_operation(self.document, "post", "/customers", self.operation)
        with self.assertRaises(ValueError):
            add_operation(with_post, "post", "/customers", self.operation)

    def test_rejects_unsupported_method(self):
        with self.assertRaises(ValueError):
            add_operation(self.document, "fetch", "/customers", self.operation)


class SecuritySchemeTests(unittest.TestCase):
    def test_build_bearer_security_scheme(self):
        self.assertEqual(
            build_bearer_security_scheme(),
            {"type": "http", "scheme": "bearer"},
        )

    def test_build_bearer_security_scheme_with_format_hint(self):
        self.assertEqual(
            build_bearer_security_scheme(bearer_format="JWT"),
            {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"},
        )

    def test_build_api_key_security_scheme_defaults_to_header(self):
        self.assertEqual(
            build_api_key_security_scheme("X-API-Key"),
            {"type": "apiKey", "name": "X-API-Key", "in": "header"},
        )

    def test_build_api_key_security_scheme_rejects_bad_location(self):
        with self.assertRaises(ValueError):
            build_api_key_security_scheme("X-API-Key", location="body")

    def test_add_security_scheme(self):
        document = build_document("OpenMimic API", "1.0.0")
        result = add_security_scheme(document, "bearerAuth", build_bearer_security_scheme())
        self.assertEqual(
            result["components"]["securitySchemes"]["bearerAuth"],
            {"type": "http", "scheme": "bearer"},
        )

    def test_add_security_scheme_does_not_mutate_original(self):
        document = build_document("OpenMimic API", "1.0.0")
        add_security_scheme(document, "bearerAuth", build_bearer_security_scheme())
        self.assertNotIn("components", document)

    def test_rejects_duplicate_security_scheme_name(self):
        document = build_document("OpenMimic API", "1.0.0")
        with_scheme = add_security_scheme(document, "bearerAuth", build_bearer_security_scheme())
        with self.assertRaises(ValueError):
            add_security_scheme(with_scheme, "bearerAuth", build_bearer_security_scheme())


class EndToEndAssemblyTests(unittest.TestCase):
    def test_full_document_with_operation_and_security_scheme(self):
        operation = build_operation(
            summary="Create a customer",
            request_body=None,
            responses={
                "201": build_response("Customer created", example={"id": 1}),
                "401": build_response("Authentication is required"),
            },
            security_schemes=["bearerAuth"],
        )

        document = build_document("OpenMimic API", "1.0.0")
        document = add_operation(document, "post", "/customers", operation)
        document = add_security_scheme(document, "bearerAuth", build_bearer_security_scheme())

        self.assertEqual(document["openapi"], "3.1.0")
        self.assertEqual(
            document["paths"]["/customers"]["post"]["security"],
            [{"bearerAuth": []}],
        )
        self.assertEqual(
            document["components"]["securitySchemes"]["bearerAuth"],
            {"type": "http", "scheme": "bearer"},
        )


if __name__ == "__main__":
    unittest.main()
