from dataclasses import dataclass
from typing import Any

from custom_jev_ui.components import COMPONENTS, PRESENTATION_COMPONENTS


@dataclass(frozen=True)
class Field:
    name: str
    kind: str
    currency: str | None = None


@dataclass(frozen=True)
class Parameter:
    name: str
    required: bool
    default: Any
    enum: tuple[str, ...]


@dataclass(frozen=True)
class Operation:
    id: str
    method: str
    path: str
    summary: str
    description: str
    parameters: tuple[Parameter, ...]
    response_kind: str
    fields: tuple[Field, ...]
    request_fields: tuple[Field, ...]

    @property
    def mutates(self) -> bool:
        return self.method not in {"GET", "HEAD", "OPTIONS"}


@dataclass(frozen=True)
class ComponentCandidate:
    id: str
    component: str
    operation_id: str
    description: str
    x_field: str | None = None
    y_field: str | None = None


def resolve(schema: dict[str, Any], document: dict[str, Any]) -> dict[str, Any]:
    if "$ref" in schema:
        node: Any = document
        for part in schema["$ref"].removeprefix("#/").split("/"):
            node = node[part.replace("~1", "/").replace("~0", "~")]
        return resolve(node, document)
    if "anyOf" in schema:
        variants = [variant for variant in schema["anyOf"] if variant.get("type") != "null"]
        if variants:
            return resolve(variants[0], document)
    return schema


def kind(schema: dict[str, Any], document: dict[str, Any]) -> str:
    item = resolve(schema, document)
    if item.get("format") in {"date", "date-time"}:
        return "date"
    if item.get("type") in {"integer", "number"}:
        return "number"
    return item.get("type", "unknown")


def field(name: str, schema: dict[str, Any], document: dict[str, Any]) -> Field:
    return Field(name, kind(schema, document), resolve(schema, document).get("x-currency"))


def parse_openapi(document: dict[str, Any]) -> dict[str, Operation]:
    operations: dict[str, Operation] = {}
    for path, path_item in document.get("paths", {}).items():
        for method, definition in path_item.items():
            if method.upper() not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
                continue
            operation_id = definition.get("operationId")
            if not operation_id or operation_id in operations:
                raise ValueError(f"Missing or duplicate operationId for {method.upper()} {path}")
            response = definition.get("responses", {}).get("200", {})
            response_schema = response.get("content", {}).get("application/json", {}).get("schema", {})
            shape = resolve(response_schema, document)
            response_kind = shape.get("type", "unknown")
            item_shape = resolve(shape.get("items", {}), document) if response_kind == "array" else shape
            fields = tuple(field(name, field_schema, document) for name, field_schema in item_shape.get("properties", {}).items())
            body_schema = definition.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {})
            body_shape = resolve(body_schema, document)
            request_fields = tuple(field(name, field_schema, document) for name, field_schema in body_shape.get("properties", {}).items())
            parameters = []
            for raw in definition.get("parameters", []):
                parameter = resolve(raw, document)
                schema = resolve(parameter.get("schema", {}), document)
                parameters.append(
                    Parameter(
                        name=parameter["name"],
                        required=parameter.get("required", False),
                        default=schema.get("default"),
                        enum=tuple(schema.get("enum", [])),
                    )
                )
            operations[operation_id] = Operation(
                id=operation_id,
                method=method.upper(),
                path=path,
                summary=definition.get("summary") or definition.get("description") or operation_id,
                description=definition.get("description") or definition.get("summary") or operation_id,
                parameters=tuple(parameters),
                response_kind=response_kind,
                fields=fields,
                request_fields=request_fields,
            )
    return operations


def candidates(operations: dict[str, Operation]) -> list[ComponentCandidate]:
    result: list[ComponentCandidate] = []
    for operation in operations.values():
        for component in COMPONENTS:
            if component.mutation != operation.mutates:
                continue
            if operation.mutates:
                if operation.request_fields:
                    result.append(ComponentCandidate(f"{operation.id}:form", "form", operation.id, f"Form to {operation.description}"))
                continue
            if component.response_kind != operation.response_kind:
                continue
            x = next((field.name for field in operation.fields if field.kind == component.x_kind), None)
            y = next((field.name for field in operation.fields if field.kind == component.y_kind), None)
            if component.x_kind and not x or component.y_kind and not y:
                continue
            suffix = f":{x}" if x else ""
            result.append(ComponentCandidate(
                f"{operation.id}:{component.id}{suffix}",
                component.id,
                operation.id,
                f"{component.id} showing {operation.description}",
                x,
                y,
            ))
    presentation_descriptions = {
        "mega-nav": "a polished product navigation with grouped destinations and a primary action",
        "hero": "an editorial hero with a clear value proposition and primary actions",
        "announcement": "a compact announcement for timely product news",
        "feature-grid": "a visual capability grid grounded in the connected service operations",
        "logo-cloud": "a trust row for verified customer, partner, or integration names",
        "stat-strip": "a concise strip of trustworthy facts derived from the service catalog",
        "testimonial": "a prominent customer quote when a verified testimonial source is available",
        "pricing-table": "a plan comparison when verified pricing data is available",
        "comparison-table": "a structured side-by-side comparison",
        "media-panel": "a rich product preview that makes the service experience tangible",
        "article-grid": "an editorial collection of guides, stories, or resources",
        "carousel": "an interactive carousel for a small set of visual highlights",
        "steps": "a clear numbered process or onboarding sequence",
        "faq": "an expandable frequently asked questions section",
        "cta-banner": "a strong closing call to action",
        "footer": "a complete responsive site footer",
    }
    result.extend(
        ComponentCandidate(
            f"presentation:{component.id}",
            component.id,
            "__presentation__",
            presentation_descriptions[component.id],
        )
        for component in PRESENTATION_COMPONENTS
    )
    return result
