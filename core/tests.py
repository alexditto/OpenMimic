import json

from django.test import TestCase
from django.urls import reverse


class GenerateOperationViewTests(TestCase):
    def _valid_payload(self, **overrides):
        payload = {
            "method": "post",
            "path": "/customers",
            "summary": "Create a customer",
            "description": "",
            "request_body": json.dumps({"name": "Ada Lovelace", "email": "ada@example.com"}),
            "response_status": "201",
            "response_description": "Customer created",
            "response_body": json.dumps({"id": 1, "name": "Ada Lovelace"}),
        }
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

    def test_submission_without_optional_bodies_still_succeeds(self):
        payload = self._valid_payload(request_body="", response_body="")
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
        payload = self._valid_payload(response_body="{not valid json")
        response = self.client.post(reverse("generate-operation"), payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("response_body", response.context["form"].errors)

    def test_missing_required_field_is_a_form_error(self):
        payload = self._valid_payload(summary="")
        response = self.client.post(reverse("generate-operation"), payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("summary", response.context["form"].errors)
