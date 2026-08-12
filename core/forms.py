import json

from django import forms

HTTP_METHOD_CHOICES = [
    ("get", "GET"),
    ("post", "POST"),
    ("put", "PUT"),
    ("patch", "PATCH"),
    ("delete", "DELETE"),
]


INPUT_CLASSES = (
    "block w-full rounded-md border border-slate-300 px-3 py-2 text-sm "
    "shadow-sm focus:border-slate-500 focus:outline-none focus:ring-1 focus:ring-slate-500"
)


def _style_widgets(fields):
    for field in fields.values():
        field.widget.attrs["class"] = INPUT_CLASSES
        if isinstance(field.widget, forms.Textarea):
            field.widget.attrs["rows"] = 4


class OperationForm(forms.Form):
    method = forms.ChoiceField(choices=HTTP_METHOD_CHOICES)
    path = forms.CharField()
    summary = forms.CharField()
    description = forms.CharField(required=False, widget=forms.Textarea)
    request_body = forms.CharField(required=False, widget=forms.Textarea)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style_widgets(self.fields)

    def clean_request_body(self):
        raw = self.cleaned_data.get("request_body")
        if not raw:
            return None
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            raise forms.ValidationError("Enter valid JSON.")


class ResponseForm(forms.Form):
    status = forms.CharField(label="Status code")
    description = forms.CharField()
    body = forms.CharField(required=False, widget=forms.Textarea, label="Example body (JSON)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style_widgets(self.fields)

    def clean_body(self):
        raw = self.cleaned_data.get("body")
        if not raw:
            return None
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            raise forms.ValidationError("Enter valid JSON.")


ResponseFormSet = forms.formset_factory(ResponseForm, extra=0, min_num=1, validate_min=True)
