from django import forms

HTTP_METHOD_CHOICES = [
    ("get", "GET"),
    ("post", "POST"),
    ("put", "PUT"),
    ("patch", "PATCH"),
    ("delete", "DELETE"),
]


class OperationForm(forms.Form):
    """
    Collects everything needed to build one OpenAPI operation: a method +
    path, a summary, an optional request body example, and exactly one
    expected response (status code + description + optional example body).

    Fields to declare (Django Form field types, not database fields --
    there's no model here, this form doesn't persist anything):

    - method: forms.ChoiceField(choices=HTTP_METHOD_CHOICES)
    - path: forms.CharField() -- e.g. "/customers"
    - summary: forms.CharField()
    - description: forms.CharField(required=False, widget=forms.Textarea)
    - request_body: forms.CharField(required=False, widget=forms.Textarea)
      -- raw JSON text as typed by the user, NOT a parsed object (yet)
    - response_status: forms.CharField() -- e.g. "201"
    - response_description: forms.CharField()
    - response_body: forms.CharField(required=False, widget=forms.Textarea)
      -- same deal as request_body

    Then write two custom validators:

        def clean_request_body(self):
            ...

        def clean_response_body(self):
            ...

    Django calls `clean_<fieldname>` automatically for any field with that
    method defined, after the field's own validation runs. A CharField
    only knows how to check "is this a string" -- it has no idea "must be
    valid JSON" is a requirement, so that's your job here.

    Inside each one: get the raw value with `self.cleaned_data.get(...)`,
    return early if it's blank (remember these fields are optional), and
    otherwise try `json.loads(...)` on it, raising
    `forms.ValidationError("...")` if that fails.

    One thing worth deciding deliberately: what should `clean_request_body`
    *return*? Whatever you return becomes the new value in
    `self.cleaned_data['request_body']`. If you return the parsed dict
    instead of the original string, the view never has to think about JSON
    parsing at all -- it just gets a Python object (or None) straight out
    of `cleaned_data`.
    """
    pass
