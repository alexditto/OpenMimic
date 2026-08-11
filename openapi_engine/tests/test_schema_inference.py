import unittest

from openapi_engine.schema_inference import infer_schema


class InferSchemaTests(unittest.TestCase):
    def test_infers_null(self):
        self.assertEqual(infer_schema(None), {"type": "null"})

    def test_infers_boolean(self):
        self.assertEqual(infer_schema(True), {"type": "boolean"})
        self.assertEqual(infer_schema(False), {"type": "boolean"})

    def test_infers_integer(self):
        self.assertEqual(infer_schema(42), {"type": "integer"})

    def test_infers_number(self):
        self.assertEqual(infer_schema(3.14), {"type": "number"})

    def test_infers_plain_string(self):
        self.assertEqual(infer_schema("hello"), {"type": "string"})

    def test_infers_email_format(self):
        self.assertEqual(
            infer_schema("jane@example.com"),
            {"type": "string", "format": "email"},
        )

    def test_infers_date_time_format(self):
        self.assertEqual(
            infer_schema("2024-01-15T10:30:00Z"),
            {"type": "string", "format": "date-time"},
        )

    def test_infers_empty_object(self):
        self.assertEqual(infer_schema({}), {"type": "object", "properties": {}})

    def test_infers_object_with_properties(self):
        result = infer_schema({"id": 1, "name": "Ada"})
        self.assertEqual(
            result,
            {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "name": {"type": "string"},
                },
                "required": ["id", "name"],
            },
        )

    def test_infers_empty_array(self):
        self.assertEqual(infer_schema([]), {"type": "array", "items": {}})

    def test_infers_array_of_strings(self):
        self.assertEqual(
            infer_schema(["a", "b"]),
            {"type": "array", "items": {"type": "string"}},
        )

    def test_infers_nested_object_in_array(self):
        result = infer_schema([{"id": 1}])
        self.assertEqual(
            result,
            {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {"id": {"type": "integer"}},
                    "required": ["id"],
                },
            },
        )

    def test_infers_array_items_by_merging_across_all_elements(self):
        # Not just the first element: the second element's extra "name"
        # key must surface too, correctly marked optional since element 1
        # didn't have it.
        result = infer_schema([{"id": 1}, {"id": 2, "name": "Ada"}])
        self.assertEqual(
            result,
            {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "name": {"type": "string"},
                    },
                    "required": ["id"],
                },
            },
        )

    def test_boolean_is_not_confused_with_integer(self):
        # bool is a subclass of int in Python, so this is the classic trap:
        # a naive `isinstance(value, int)` check matches True/False too.
        result = infer_schema({"active": True})
        self.assertEqual(result["properties"]["active"], {"type": "boolean"})


if __name__ == "__main__":
    unittest.main()
