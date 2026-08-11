import unittest

from openapi_engine.schema_merging import merge_schemas


class MergeSchemasTests(unittest.TestCase):
    def test_requires_at_least_one_schema(self):
        with self.assertRaises(ValueError):
            merge_schemas([])

    def test_single_schema_returned_unchanged(self):
        schema = {"type": "string"}
        self.assertEqual(merge_schemas([schema]), schema)

    def test_merges_identical_scalar_types(self):
        self.assertEqual(
            merge_schemas([{"type": "integer"}, {"type": "integer"}]),
            {"type": "integer"},
        )

    def test_merging_all_null_stays_null(self):
        self.assertEqual(
            merge_schemas([{"type": "null"}, {"type": "null"}]),
            {"type": "null"},
        )

    def test_merging_string_and_null_produces_type_union(self):
        self.assertEqual(
            merge_schemas([{"type": "string"}, {"type": "null"}]),
            {"type": ["string", "null"]},
        )

    def test_merging_conflicting_non_null_types_produces_bare_union(self):
        self.assertEqual(
            merge_schemas([{"type": "string"}, {"type": "integer"}]),
            {"type": ["integer", "string"]},
        )

    def test_string_format_preserved_when_consistent(self):
        self.assertEqual(
            merge_schemas(
                [
                    {"type": "string", "format": "email"},
                    {"type": "string", "format": "email"},
                ]
            ),
            {"type": "string", "format": "email"},
        )

    def test_string_format_dropped_when_inconsistent(self):
        self.assertEqual(
            merge_schemas([{"type": "string", "format": "email"}, {"type": "string"}]),
            {"type": "string"},
        )

    def test_merges_objects_taking_union_of_properties(self):
        result = merge_schemas(
            [
                {
                    "type": "object",
                    "properties": {"id": {"type": "integer"}},
                    "required": ["id"],
                },
                {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "name": {"type": "string"},
                    },
                    "required": ["id", "name"],
                },
            ]
        )
        self.assertEqual(
            result,
            {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "name": {"type": "string"},
                },
                "required": ["id"],
            },
        )

    def test_property_missing_from_one_example_becomes_optional(self):
        result = merge_schemas(
            [
                {
                    "type": "object",
                    "properties": {"tags": {"type": "array", "items": {"type": "string"}}},
                    "required": ["tags"],
                },
                {"type": "object", "properties": {}, "required": []},
            ]
        )
        self.assertEqual(
            result,
            {
                "type": "object",
                "properties": {
                    "tags": {"type": "array", "items": {"type": "string"}}
                },
            },
        )

    def test_property_that_is_sometimes_null_stays_required_but_becomes_nullable(self):
        result = merge_schemas(
            [
                {
                    "type": "object",
                    "properties": {"nickname": {"type": "string"}},
                    "required": ["nickname"],
                },
                {
                    "type": "object",
                    "properties": {"nickname": {"type": "null"}},
                    "required": ["nickname"],
                },
            ]
        )
        self.assertEqual(
            result,
            {
                "type": "object",
                "properties": {"nickname": {"type": ["string", "null"]}},
                "required": ["nickname"],
            },
        )

    def test_merges_arrays_by_merging_item_schemas(self):
        result = merge_schemas(
            [
                {"type": "array", "items": {"type": "integer"}},
                {"type": "array", "items": {"type": "string"}},
            ]
        )
        self.assertEqual(
            result,
            {"type": "array", "items": {"type": ["integer", "string"]}},
        )

    def test_merging_array_ignores_unknown_items_from_empty_arrays(self):
        result = merge_schemas(
            [
                {"type": "array", "items": {}},
                {"type": "array", "items": {"type": "string"}},
            ]
        )
        self.assertEqual(result, {"type": "array", "items": {"type": "string"}})


if __name__ == "__main__":
    unittest.main()
