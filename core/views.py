from django.shortcuts import render

from openapi_engine.document_assembly import add_operation, build_document
from openapi_engine.operation_building import build_operation, build_request_body, build_response
from openapi_engine.validation import validate_document
from openapi_engine.yaml_serialization import serialize_to_yaml

from .forms import OperationForm


def generate_operation(request):
    """
    GET  -> render a blank OperationForm in 'core/generate.html'.

    POST -> bind the submitted data: `form = OperationForm(request.POST)`.

        If the form is invalid, Django's automatic error rendering will
        show field errors -- you just need to re-render the template with
        that bound (invalid) form, not a blank one.

        If it's valid, pull the pieces out of `form.cleaned_data` and
        build a document step by step:

        1. request_body = None if the user didn't provide one, otherwise
           build_request_body(cleaned_data['request_body']).
        2. response = build_response(
               cleaned_data['response_description'],
               example=cleaned_data['response_body'],  # None is fine here
           )
        3. operation = build_operation(
               summary=..., description=..., request_body=request_body,
               responses={cleaned_data['response_status']: response},
           )
        4. document = build_document(title="Generated API", version="1.0.0")
           document = add_operation(document, cleaned_data['method'],
                                     cleaned_data['path'], operation)
        5. errors = validate_document(document)
        6. If errors: pass them into the template context (e.g. as
           `validation_errors`) so the user can see what's wrong -- don't
           let them silently disappear, and don't crash.
           If no errors: yaml_output = serialize_to_yaml(document), passed
           into the template context.

    Render 'core/generate.html' at the end of both branches, always
    passing at least `form` in the context.
    """
    raise NotImplementedError
