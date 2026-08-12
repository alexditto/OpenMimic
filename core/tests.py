import json

from django.test import TestCase
from django.urls import reverse


class GenerateOperationViewTests(TestCase):
    def _valid_payload(self, responses=None, **overrides):
        if responses is None:
            responses = [
                {
                    "status": "201",
                    "description": "Customer created",
                    "body": json.dumps({"id": 1, "name": "Ada Lovelace"}),
                }
            ]

        payload = {
            "method": "post",
            "path": "/customers",
            "summary": "Create a customer",
            "description": "",
            "request_body": json.dumps({"name": "Ada Lovelace", "email": "ada@example.com"}),
            "responses-TOTAL_FORMS": str(len(responses)),
            "responses-INITIAL_FORMS": "0",
            "responses-MIN_NUM_FORMS": "0",
            "responses-MAX_NUM_FORMS": "1000",
        }
        for index, response in enumerate(responses):
            payload[f"responses-{index}-status"] = response["status"]
            payload[f"responses-{index}-description"] = response["description"]
            payload[f"responses-{index}-body"] = response["body"]

        payload.update(overrides)
        return payload

    def test_get_renders_a_blank_form(self):
        response = self.client.get(reverse("generate-operation"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<form")
        self.assertFalse(response.context["form"].is_bound)

    def test_valid_submission_renders_yaml(self):
        response = self.client.post(reverse("generate-operation"), self._valid_payload())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "openapi: 3.1.0")
        self.assertContains(response, "/customers:")
        self.assertNotIn("validation_errors", response.context)

    def test_multiple_responses_all_appear_in_the_document(self):
        responses = [
            {
                "status": "201",
                "description": "Customer created",
                "body": json.dumps({"id": 1, "name": "Ada Lovelace"}),
            },
            {"status": "401", "description": "Authentication is required", "body": ""},
            {"status": "422", "description": "Request validation failed", "body": ""},
        ]
        response = self.client.post(reverse("generate-operation"), self._valid_payload(responses=responses))
        self.assertEqual(response.status_code, 200)
        yaml_output = response.context["yaml_output"]
        self.assertIn("'201'", yaml_output)
        self.assertIn("'401'", yaml_output)
        self.assertIn("'422'", yaml_output)

    def test_submission_without_optional_bodies_still_succeeds(self):
        payload = self._valid_payload(request_body="")
        payload["responses-0-body"] = ""
        response = self.client.post(reverse("generate-operation"), payload)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "openapi: 3.1.0")
        self.assertNotIn("requestBody", response.context["yaml_output"])

    def test_invalid_json_in_request_body_is_a_form_error_not_a_crash(self):
        payload = self._valid_payload(request_body="{not valid json")
        response = self.client.post(reverse("generate-operation"), payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("request_body", response.context["form"].errors)

    def test_invalid_json_in_response_body_is_a_form_error(self):
        payload = self._valid_payload()
        payload["responses-0-body"] = "{not valid json"
        response = self.client.post(reverse("generate-operation"), payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("body", response.context["formset"].errors[0])

    def test_missing_required_field_is_a_form_error(self):
        payload = self._valid_payload(summary="")
        response = self.client.post(reverse("generate-operation"), payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("summary", response.context["form"].errors)

    def test_at_least_one_response_is_required(self):
        payload = self._valid_payload()
        payload["responses-0-status"] = ""
        payload["responses-0-description"] = ""
        payload["responses-0-body"] = ""
        response = self.client.post(reverse("generate-operation"), payload)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["formset"].non_form_errors())
