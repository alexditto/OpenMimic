"""
Serializes an assembled OpenAPI document (a plain dict) into YAML text.
"""
import yaml


def serialize_to_yaml(document):
    return yaml.safe_dump(document, sort_keys=False, default_flow_style=False, allow_unicode=True)
