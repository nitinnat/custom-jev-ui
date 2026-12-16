import logging
import os
import re
from typing import Any

from typesafe_sdk import AsyncTypeSafeClient, Choice, Noul, Score

from custom_jev_ui.catalog import ComponentCandidate, Operation, candidates

logger = logging.getLogger(__name__)


def parameter_options(parameter: Any, request: str) -> dict[str, tuple[Any, str]]:
    options: dict[str, tuple[Any, str]] = {"omit": (None, "Do not set this optional parameter.")}
    if parameter.default is not None:
        options["default"] = (parameter.default, f"Use the API default value {parameter.default}.")
    if parameter.name.lower() in {"days", "period_days", "lookback_days"}:
        match = re.search(r"\b(\d{1,4})\s*days?\b", request, re.IGNORECASE)
        if match:
            options["request_number"] = (int(match.group(1)), f"Use the {match.group(1)} days stated by the user.")
    for index, value in enumerate(parameter.enum):
        options[f"enum_{index}"] = (value, f"Use the value {value}.")
    if parameter.required:
        options.pop("omit", None)
    return options


def sort_options(operation: Operation) -> dict[str, tuple[dict[str, str] | None, str]]:
    options: dict[str, tuple[dict[str, str] | None, str]] = {"service": (None, "Keep the order returned by the service.")}
    for field in operation.fields:
        if field.kind in {"number", "date"}:
            options[f"{field.name}_desc"] = ({"field": field.name, "direction": "desc"}, f"Largest or latest {field.name} first.")
            options[f"{field.name}_asc"] = ({"field": field.name, "direction": "asc"}, f"Smallest or earliest {field.name} first.")
    return options


async def make_plan(
    request: str,
    previous: dict[str, Any] | None,
    operations: dict[str, Operation],
) -> tuple[dict[str, Any], dict[str, Any]]:
    if not os.getenv("TYPESAFE_API_KEY"):
        raise RuntimeError("TYPESAFE_API_KEY is not configured")
    choices = candidates(operations)
    if not choices:
        return {"version": 1, "revision": 1, "components": []}, {"reason": "No readable operations were found"}

    state = {
        "latest_request": request,
        "current_design": (previous or {}).get("design"),
        "current_shell": (previous or {}).get("shell"),
        "current_components": [
            {"type": node.get("type"), "operationId": node.get("operationId")}
            for node in (previous or {}).get("components", [])
        ],
        "available_operations": [
            {"id": operation.id, "description": operation.description}
            for operation in operations.values()
        ],
    }
    questions: dict[str, Any] = {
        "capability": Choice(
            instructions="Which operation directly provides data or an action for at least one part of latest_request? Ignore requests about layout, color, and presentation when judging API capability. A merely related resource is not a match.",
            criteria={
                **{operation.id: operation.description for operation in operations.values()},
                "__presentation__": "Use approved presentation components without a backend data operation.",
                "none": "No available operation directly provides the requested resource or action.",
            },
        ),
        "revision_mode": Choice(
            instructions="Should `latest_request` add to the current UI, refine the current UI, or replace it with a different task?",
            criteria={
                "add": "The user wants additional information or components alongside the current UI.",
                "refine": "The user changes filters or presentation of the current task.",
                "replace": "The user starts a different task; the old UI is no longer useful.",
            },
        ),
        "restyle": Noul(instructions="Does latest_request ask for a different visual style, page structure, navigation, header, or overall presentation?"),
        "presentation_intent": Noul(instructions="Does latest_request explicitly ask for a public landing page, marketing page, product story, onboarding page, pricing page, or other editorial presentation rather than an application dashboard or task UI?"),
        "palette": Choice(instructions="Choose a visual color direction fitting latest_request and its task.", criteria={"violet": "Expressive violet", "ocean": "Calm blue and cyan", "forest": "Organic green", "ember": "Warm orange and coral", "mono": "Restrained grayscale"}),
        "appearance": Choice(instructions="Choose the page appearance that best serves latest_request.", criteria={"light": "Bright and airy", "dark": "Dark command center", "contrast": "High contrast editorial"}),
        "density": Choice(instructions="Choose information density for latest_request.", criteria={"comfortable": "Spacious", "compact": "Dense analytical", "expressive": "Large visual emphasis"}),
        "surface": Choice(instructions="Choose the treatment of panels and sections.", criteria={"cards": "Distinct elevated cards", "outlined": "Thin outlined panels", "flat": "Open sections with minimal boxes", "glass": "Translucent layered panels"}),
        "typography": Choice(instructions="Choose the page typography character for latest_request.", criteria={"geometric": "Modern geometric", "editorial": "Expressive editorial", "technical": "Precise technical"}),
        "corners": Choice(instructions="Choose the shape language for panels and controls.", criteria={"soft": "Generously rounded", "moderate": "Balanced", "sharp": "Squared and precise"}),
        "navigation": Choice(instructions="Choose the page navigation arrangement for latest_request.", criteria={"sidebar": "Persistent side navigation", "top": "Horizontal top navigation", "rail": "Compact icon rail", "minimal": "Minimal brand and controls"}),
        "header": Choice(instructions="Choose the page introduction treatment for latest_request.", criteria={"hero": "Large editorial heading", "compact": "Compact utility heading", "banner": "Colorful visual banner", "none": "Start directly with content"}),
        "composer": Choice(instructions="Choose where the ongoing conversational request box should live.", criteria={"top": "Below the header", "dock": "Docked to the bottom", "side": "In an adjacent panel"}),
        "composition": Choice(instructions="Choose how multiple content components should be organized for latest_request.", criteria={"grid": "Visible responsive dashboard grid", "tabs": "Focused tabbed workspace", "accordion": "Expandable sequence of sections"}),
        "inspection": Choice(instructions="Choose how a user should inspect a record from a data view.", criteria={"dialog": "Centered detail dialog", "sheet": "Side detail panel"}),
    }
    for index, candidate in enumerate(choices):
        key = f"candidate_{index}"
        questions[f"{key}_show"] = Noul(
            instructions=f"Would a {candidate.description} help satisfy `latest_request`? Judge this candidate on its own."
        )
        questions[f"{key}_width"] = Choice(
            instructions=f"If shown, how much horizontal space should {candidate.description} occupy for `latest_request`?",
            criteria={"third": "One third of a desktop row.", "half": "Half of a desktop row.", "full": "A full desktop row."},
        )
        questions[f"{key}_priority"] = Score(
            instructions=f"How visually prominent should {candidate.description} be for `latest_request`?",
            criteria=["Secondary", "Useful supporting information", "Important", "Primary focus"],
        )
        questions[f"{key}_height"] = Choice(
            instructions=f"Choose the intrinsic height for {candidate.description}. Metric and detail summaries should usually be short; charts need medium or tall plotting room; record views should be compact unless they are the primary task.",
            criteria={"short": "Compact region.", "medium": "Standard region.", "tall": "Extra vertical room."},
        )
        questions[f"{key}_treatment"] = Choice(
            instructions=f"Choose the interaction or presentation treatment for {candidate.description}.",
            criteria={"standard": "Clear standard view", "explore": "Interactive exploration with controls", "spotlight": "Large visual focal point", "compact": "Dense summary"},
        )
    view_options: dict[str, dict[str, str]] = {}
    for operation in operations.values():
        compatible = [candidate for candidate in choices if candidate.operation_id == operation.id]
        if len(compatible) < 2:
            continue
        key = f"view_{operation.id}"
        view_options[key] = {f"option_{index}": candidate.id for index, candidate in enumerate(compatible)}
        questions[key] = Choice(
            instructions=f"Choose the single strongest UI representation for {operation.description} in latest_request. Prefer a chart for trends or comparisons and a row view for record inspection. Avoid showing the same dataset twice.",
            criteria={
                **{name: candidate.description for name, candidate in zip(view_options[key], compatible)},
                "multiple": "Use two representations only when latest_request explicitly asks to see the same data in multiple forms.",
            },
        )
    option_map: dict[str, tuple[str, str, dict[str, tuple[Any, str]]]] = {}
    for operation in operations.values():
        if operation.mutates:
            continue
        for parameter in operation.parameters:
            options = parameter_options(parameter, request)
            if len(options) < 2:
                continue
            key = f"param_{operation.id}_{parameter.name}"
            option_map[key] = (operation.id, parameter.name, options)
            questions[key] = Choice(
                instructions=f"For operation {operation.id} ({operation.description}), what value should parameter {parameter.name} use for `latest_request`?",
                criteria={name: description for name, (_, description) in options.items()},
            )
    sort_map: dict[str, dict[str, tuple[dict[str, str] | None, str]]] = {}
    for operation in operations.values():
        options = sort_options(operation)
        if operation.mutates or operation.response_kind != "array" or len(options) < 2:
            continue
        sort_map[operation.id] = options
        questions[f"sort_{operation.id}"] = Choice(
            instructions=f"How should records from {operation.description} be ordered for `latest_request`? Pick a field only when the request implies an order such as largest, smallest, newest, or oldest.",
            criteria={name: description for name, (_, description) in options.items()},
        )

    logger.info("[MAKE_PLAN] questions=%s candidates=%s", len(questions), len(choices))
    async with AsyncTypeSafeClient(model="jev-latest") as client:
        response = await client.system_one(state=state, questions=questions)
    mode = response.choices["revision_mode"].choice
    capability = response.choices["capability"].choice
    presentation_intent = response.nouls["presentation_intent"].noul >= 0.55
    selected: list[tuple[ComponentCandidate, float, float, str, str, str]] = []
    for index, candidate in enumerate(choices):
        key = f"candidate_{index}"
        relevance = response.nouls[f"{key}_show"].noul
        if relevance >= 0.55:
            selected.append((candidate, response.scores[f"{key}_priority"].score, relevance, response.choices[f"{key}_width"].choice, response.choices[f"{key}_height"].choice, response.choices[f"{key}_treatment"].choice))
    selected.sort(key=lambda item: (-item[1], -item[2], item[0].id))
    chosen_views = {
        operation_id: response.choices[key].choice
        for key, operation_id in ((key, key.removeprefix("view_")) for key in view_options)
    }
    selected = [
        item for item in selected
        if item[0].operation_id not in chosen_views
        or chosen_views[item[0].operation_id] == "multiple"
        or view_options[f"view_{item[0].operation_id}"][chosen_views[item[0].operation_id]] == item[0].id
    ]
    if not presentation_intent:
        selected = [item for item in selected if item[0].operation_id != "__presentation__"]
    presentation_only = capability == "none" and previous and response.nouls["restyle"].noul >= 0.55
    if capability == "none":
        selected = [item for item in selected if item[0].operation_id == "__presentation__"]
        mode = "refine" if presentation_only else "replace"

    params_by_operation: dict[str, dict[str, Any]] = {}
    for key, (operation_id, name, options) in option_map.items():
        value = options[response.choices[key].choice][0]
        if value is not None:
            params_by_operation.setdefault(operation_id, {})[name] = value

    sorts = {operation_id: options[response.choices[f"sort_{operation_id}"].choice][0] for operation_id, options in sort_map.items()}
    nodes = []
    used_views: set[tuple[str, str]] = set()
    for candidate, _, _, width, height, treatment in selected:
        family = "chart" if candidate.component.endswith("chart") else "rows" if candidate.component in {"table", "list", "cards", "timeline"} else "object" if candidate.component in {"metrics", "detail"} else candidate.component
        view_key = (candidate.operation_id, family)
        if view_key in used_views:
            continue
        used_views.add(view_key)
        nodes.append({
            "id": candidate.id,
            "type": candidate.component,
            "title": (candidate.description if candidate.operation_id == "__presentation__" else operations[candidate.operation_id].summary).rstrip("."),
            "operationId": candidate.operation_id,
            "parameters": params_by_operation.get(candidate.operation_id, {}),
            "fields": {"x": candidate.x_field, "y": candidate.y_field},
            "layout": {"order": len(nodes) + 1, "width": width, "height": height},
            "treatment": treatment,
            "sort": sorts.get(candidate.operation_id) if family == "rows" else None,
        })
        if len(nodes) == (12 if presentation_intent else 6):
            break

    if mode == "add" and previous:
        current_ids = {node["id"] for node in nodes}
        nodes = [node for node in previous.get("components", []) if node.get("id") not in current_ids] + nodes
    if presentation_only:
        nodes = previous["components"]
    redesign = not previous or not previous.get("design") or not previous.get("shell") or response.nouls["restyle"].noul >= 0.55
    design = {key: response.choices[key].choice for key in ("palette", "appearance", "density", "surface", "typography", "corners")} if redesign else previous["design"]
    shell = {key: response.choices[key].choice for key in ("navigation", "header", "composer", "composition", "inspection")} if redesign else previous["shell"]
    plan = {"version": 2, "revision": (previous or {}).get("revision", 0) + 1, "design": design, "shell": shell, "components": nodes}
    diagnostics = {
        "mode": mode,
        "capability": capability,
        "model": getattr(response, "model", None),
        "requestId": getattr(response, "request_id", None),
        "candidateCount": len(choices),
        "selectedCount": len(nodes),
        "presentationIntent": presentation_intent,
    }
    logger.info("[MAKE_PLAN] mode=%s selected=%s revision=%s", mode, len(nodes), plan["revision"])
    return plan, diagnostics
