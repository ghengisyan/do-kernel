"""A self-contained JSON Schema validator for the EC payload schema.

The alpha kernel ships no third-party dependencies. Rather than hand-code validation next to
the schema (and letting the two drift), this module interprets the JSON Schema subset that
``schema/ec_payload.schema.json`` actually uses: local ``$ref``, ``type``, ``properties``,
``required``, ``additionalProperties``, ``items``, ``enum``, ``const``, ``minLength``,
``minItems``, ``maxItems``, ``minimum``, ``maximum``, ``exclusiveMinimum``,
``exclusiveMaximum``, ``pattern``, ``allOf``, ``anyOf``, and ``oneOf``.

If the optional ``jsonschema`` package is installed, the test suite cross-checks this
validator against the real draft 2020-12 implementation; the runtime path does not require
it.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from .paths import SCHEMA_PATH, PayloadError, load_json

_ANNOTATIONS = {
    "$schema",
    "$id",
    "title",
    "description",
    "default",
    "examples",
    "$comment",
    "$defs",
    "deprecated",
    "readOnly",
    "writeOnly",
}


@dataclass(frozen=True)
class SchemaIssue:
    """One schema validation issue with a JSON path."""

    path: str
    message: str

    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


def _json_equal(left: Any, right: Any) -> bool:
    """Equality that does not treat ``True`` as ``1`` (JSON has separate booleans)."""
    if isinstance(left, bool) != isinstance(right, bool):
        return False
    return left == right


def _type_ok(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    return True


def _type_name(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__


def _resolve_ref(ref: str, root: dict[str, Any]) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise PayloadError(f"unsupported $ref (only local refs are supported): {ref}")
    node: Any = root
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            raise PayloadError(f"unresolvable $ref: {ref}")
        node = node[part]
    if not isinstance(node, dict):
        raise PayloadError(f"$ref does not resolve to a schema object: {ref}")
    return node


def _child_path(path: str, key: str) -> str:
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
        return f"{path}.{key}"
    return f"{path}[{json.dumps(key)}]"


def _issues_for(value: Any, schema: dict[str, Any] | bool, root: dict[str, Any], path: str) -> list[SchemaIssue]:
    """Return the issues for *value* against *schema* (empty list = valid)."""
    if schema is True:
        return []
    if schema is False:
        return [SchemaIssue(path, "no value is allowed here")]
    if not isinstance(schema, dict):
        return [SchemaIssue(path, "internal error: invalid schema node")]

    issues: list[SchemaIssue] = []

    ref = schema.get("$ref")
    if isinstance(ref, str):
        target = _resolve_ref(ref, root)
        issues.extend(_issues_for(value, target, root, path))

    if "type" in schema:
        expected = schema["type"]
        options = expected if isinstance(expected, list) else [expected]
        if not any(_type_ok(value, opt) for opt in options):
            wanted = " or ".join(str(o) for o in options)
            issues.append(SchemaIssue(path, f"expected {wanted}, got {_type_name(value)}"))
            return issues

    if "const" in schema and not _json_equal(value, schema["const"]):
        issues.append(SchemaIssue(path, f"must equal {schema['const']!r}"))

    if "enum" in schema and not any(_json_equal(value, option) for option in schema["enum"]):
        rendered = ", ".join(repr(option) for option in schema["enum"])
        issues.append(SchemaIssue(path, f"must be one of [{rendered}]"))

    for keyword in ("allOf",):
        if keyword in schema:
            for sub in schema[keyword]:
                issues.extend(_issues_for(value, sub, root, path))

    if "anyOf" in schema:
        if not any(not _issues_for(value, sub, root, path) for sub in schema["anyOf"]):
            issues.append(SchemaIssue(path, "does not match any allowed alternative (anyOf)"))

    if "oneOf" in schema:
        matches = sum(1 for sub in schema["oneOf"] if not _issues_for(value, sub, root, path))
        if matches != 1:
            issues.append(
                SchemaIssue(path, f"must match exactly one allowed alternative (oneOf); matched {matches}")
            )

    if isinstance(value, dict):
        required = schema.get("required", [])
        for key in required:
            if key not in value:
                issues.append(SchemaIssue(_child_path(path, key), "required property is missing"))
        properties = schema.get("properties", {})
        for key, sub in properties.items():
            if key in value:
                issues.extend(_issues_for(value[key], sub, root, _child_path(path, key)))
        extra = schema.get("additionalProperties", True)
        if extra is not True:
            for key in value:
                if key in properties:
                    continue
                if extra is False:
                    issues.append(SchemaIssue(_child_path(path, key), "additional property is not allowed"))
                else:
                    issues.extend(_issues_for(value[key], extra, root, _child_path(path, key)))

    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            issues.append(SchemaIssue(path, f"must contain at least {schema['minItems']} item(s)"))
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            issues.append(SchemaIssue(path, f"must contain at most {schema['maxItems']} item(s)"))
        item_schema = schema.get("items")
        if item_schema is not None:
            for index, item in enumerate(value):
                issues.extend(_issues_for(item, item_schema, root, f"{path}[{index}]"))

    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            issues.append(SchemaIssue(path, f"must be at least {schema['minLength']} character(s) long"))
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            issues.append(SchemaIssue(path, f"must be at most {schema['maxLength']} character(s) long"))
        pattern = schema.get("pattern")
        if isinstance(pattern, str) and re.search(pattern, value) is None:
            issues.append(SchemaIssue(path, f"does not match pattern {pattern!r}"))

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            issues.append(SchemaIssue(path, f"must be >= {schema['minimum']}"))
        if "maximum" in schema and value > schema["maximum"]:
            issues.append(SchemaIssue(path, f"must be <= {schema['maximum']}"))
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            issues.append(SchemaIssue(path, f"must be > {schema['exclusiveMinimum']}"))
        if "exclusiveMaximum" in schema and value >= schema["exclusiveMaximum"]:
            issues.append(SchemaIssue(path, f"must be < {schema['exclusiveMaximum']}"))

    return issues


@lru_cache(maxsize=1)
def load_schema() -> dict[str, Any]:
    """Load and cache the EC payload schema."""
    schema = load_json(SCHEMA_PATH, what="schema")
    if not isinstance(schema, dict):
        raise PayloadError(f"schema must be a JSON object: {SCHEMA_PATH}")
    return schema


@lru_cache(maxsize=1)
def _schema() -> dict[str, Any]:
    return load_schema()


def validate_instance(instance: Any, schema: dict[str, Any] | None = None) -> list[SchemaIssue]:
    """Validate *instance* against the EC payload schema (or an explicit schema)."""
    root = schema if schema is not None else _schema()
    return _issues_for(instance, root, root, "$")


def validate_payload(payload: Any) -> list[SchemaIssue]:
    """Validate a payload against the shipped schema."""
    return validate_instance(payload, _schema())
