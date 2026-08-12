from django.shortcuts import render

from openapi_engine.document_assembly import add_operation, build_document
from openapi_engine.operation_building import build_operation, build_request_body, build_response
from openapi_engine.validation import validate_document
from openapi_engine.yaml_serialization import serialize_to_yaml

from .forms import OperationForm, ResponseFormSet


def generate_operation(request):
    if request.method != "POST":
        context = {"form": OperationForm(), "formset": ResponseFormSet(prefix="responses")}
        return render(request, "core/generate.html", context)

    form = OperationForm(request.POST)
    formset = ResponseFormSet(request.POST, prefix="responses")
    context = {"form": form, "formset": formset}

    if not (form.is_valid() and formset.is_valid()):
        return render(request, "core/generate.html", context)

    data = form.cleaned_data

    request_body = None
    if data["request_body"] is not None:
        request_body = build_request_body(data["request_body"])

    responses = {
        response_data["status"]: build_response(response_data["description"], example=response_data["body"])
        for response_data in formset.cleaned_data
        if response_data
    }

    operation = build_operation(
        summary=data["summary"],
        description=data["description"],
        request_body=request_body,
        responses=responses,
    )

    document = build_document(title="Generated API", version="1.0.0")
    document = add_operation(document, data["method"], data["path"], operation)

    errors = validate_document(document)
    if errors:
        context["validation_errors"] = errors
    else:
        context["yaml_output"] = serialize_to_yaml(document)

    return render(request, "core/generate.html", context)
