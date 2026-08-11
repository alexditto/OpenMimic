import unittest

from openapi_engine.operation_building import (
    build_operation,
    build_parameter,
    build_request_body,
    build_response,
)


class BuildParameterTests(unittest.TestCase):
    def test_path_parameter_is_always_required(self):
        parameter = build_parameter("customer_id", "path", example="abc123", required=False)
        self.assertTrue(parameter["required"])

    def test_path_parameter_includes_inferred_schema(self):
        parameter = build_parameter("customer_id", "path", example="abc123")
        self.assertEqual(parameter["schema"], {"type": "string"})

    def test_query_parameter_defaults_to_not_required(self):
        parameter = build_parameter("include_archived", "query")
        self.assertFalse(parameter["required"])
        self.assertNotIn("schema", parameter)

    def test_query_parameter_required_can_be_set_explicitly(self):
        parameter = build_parameter("api_version", "query", required=True)
        self.assertTrue(parameter["required"])

    def test_rejects_unsupported_location(self):
        with self.assertRaises(ValueError):
            build_parameter("session", "cookie")


class BuildRequestBodyTests(unittest.TestCase):
    def test_builds_request_body_with_inferred_schema(self):
        body = build_request_body({"name": "Ada"})
        self.assertEqual(
            body,
            {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {"name": {"type": "string"}},
                            "required": ["name"],
                        }
                    }
                },
            },
        )

    def test_request_body_can_be_marked_optional(self):
        body = build_request_body({"name": "Ada"}, required=False)
        self.assertFalse(body["required"])


class BuildResponseTests(unittest.TestCase):
    def test_response_without_example_has_no_content(self):
        response = build_response("Authentication required")
        self.assertEqual(response, {"description": "Authentication required"})

    def test_response_with_example_includes_inferred_schema(self):
        response = build_response("Customer created", example={"id": 1})
        self.assertEqual(
            response,
            {
                "description": "Customer created",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "properties": {"id": {"type": "integer"}},
                            "required": ["id"],
                        }
                    }
                },
            },
        )


class BuildOperationTests(unittest.TestCase):
    def test_requires_at_least_one_response(self):
        with self.assertRaises(ValueError):
            build_operation(summary="Create a customer", responses={})

    def test_minimal_operation(self):
        operation = build_operation(
            summary="Create a customer",
            responses={"201": build_response("Customer created")},
        )
        self.assertEqual(
            operation,
            {
                "summary": "Create a customer",
                "responses": {"201": {"description": "Customer created"}},
            },
        )

    def test_operation_has_no_method_or_path(self):
        operation = build_operation(
            summary="Create a customer",
            responses={"201": build_response("Customer created")},
        )
        self.assertNotIn("method", operation)
        self.assertNotIn("path", operation)

    def test_full_operation_assembly(self):
        operation = build_operation(
            summary="Create a customer",
            description="Creates a new customer record.",
            parameters=[build_parameter("api_version", "header", required=True)],
            request_body=build_request_body({"name": "Ada"}),
            responses={
                "201": build_response("Customer created", example={"id": 1}),
                "409": build_response("Customer already exists"),
            },
            security_schemes=["bearerAuth"],
        )
        self.assertEqual(operation["summary"], "Create a customer")
        self.assertEqual(operation["description"], "Creates a new customer record.")
        self.assertEqual(
            operation["parameters"],
            [{"name": "api_version", "in": "header", "required": True}],
        )
        self.assertIn("requestBody", operation)
        self.assertEqual(set(operation["responses"].keys()), {"201", "409"})
        self.assertEqual(operation["security"], [{"bearerAuth": []}])


if __name__ == "__main__":
    unittest.main()
