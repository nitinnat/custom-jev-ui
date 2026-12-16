import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager
from dataclasses import asdict
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from custom_jev_ui.catalog import Operation, candidates, parse_openapi
from custom_jev_ui.planner import make_plan, sort_options

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
operations: dict[str, Operation] = {}
service_title = "Connected service"


@asynccontextmanager
async def lifespan(_: FastAPI):
    global service_title
    url = os.environ["SERVICE_OPENAPI_URL"]
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(url)
        response.raise_for_status()
    document = response.json()
    operations.update(parse_openapi(document))
    service_title = document.get("info", {}).get("title", service_title)
    logger.info("[CATALOG] loaded_operations=%s source=%s", len(operations), url)
    yield


app = FastAPI(title="Custom Jev UI Planner", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class ExperienceRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    previousPlan: dict[str, Any] | None = None


class ActionRequest(BaseModel):
    operationId: str
    input: dict[str, Any]
    confirmed: bool


def validate(plan: dict[str, Any]) -> None:
    allowed_candidates = {candidate.id: candidate for candidate in candidates(operations)}
    for node in plan["components"]:
        candidate = allowed_candidates.get(node["id"])
        if not candidate or node["operationId"] != candidate.operation_id or node["type"] != candidate.component:
            raise ValueError(f"Invalid component binding: {node.get('id')}")
        if candidate.operation_id == "__presentation__":
            continue
        operation = operations[candidate.operation_id]
        if operation.mutates and node["type"] != "form":
            raise ValueError("Mutating operations require an action component")
        allowed_params = {parameter.name for parameter in operation.parameters}
        if not set(node["parameters"]) <= allowed_params:
            raise ValueError(f"Invalid parameters for {operation.id}")
        if node.get("sort") not in [value for value, _ in sort_options(operation).values()]:
            raise ValueError(f"Invalid sort for {operation.id}")
        if node["layout"]["width"] not in {"third", "half", "full"}:
            raise ValueError("Invalid component width")


async def fetch_data(plan: dict[str, Any]) -> dict[str, Any]:
    base_url = os.environ["SERVICE_BASE_URL"]
    def key(node: dict[str, Any]) -> tuple[str, str]:
        return node["operationId"], json.dumps(node["parameters"], sort_keys=True)

    unique = {key(node): node for node in plan["components"]}
    async with httpx.AsyncClient(base_url=base_url, timeout=15) as client:
        async def fetch(node: dict[str, Any]) -> tuple[tuple[str, str], Any]:
            if node["operationId"] == "__presentation__":
                return key(node), None
            operation = operations[node["operationId"]]
            if operation.mutates:
                return key(node), {"pendingAction": True}
            try:
                response = await client.get(operation.path, params=node["parameters"])
                response.raise_for_status()
                return key(node), response.json()
            except httpx.HTTPError as error:
                logger.warning("[FETCH_DATA] operation=%s error=%s", operation.id, type(error).__name__)
                return key(node), {"error": f"Unable to load {operation.id}"}

        pairs = await asyncio.gather(*(fetch(node) for node in unique.values()))
    results = dict(pairs)
    return {node["id"]: results[key(node)] for node in plan["components"]}


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "operations": len(operations)}


@app.get("/api/catalog")
def catalog() -> dict[str, Any]:
    return {
        "service": service_title,
        "operations": [
            {
                "id": operation.id,
                "method": operation.method,
                "description": operation.description,
                "fields": [asdict(field) for field in operation.fields],
                "requestFields": [{"name": field.name, "kind": field.kind} for field in operation.request_fields],
            }
            for operation in operations.values()
        ],
        "components": sorted({candidate.component for candidate in candidates(operations)}),
    }


@app.post("/api/experience")
async def experience(body: ExperienceRequest) -> dict[str, Any]:
    logger.info("[EXPERIENCE] message_length=%s previous_revision=%s", len(body.message), (body.previousPlan or {}).get("revision"))
    try:
        plan, diagnostics = await make_plan(body.message, body.previousPlan, operations)
        validate(plan)
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except ValueError as error:
        logger.warning("[EXPERIENCE] invalid_plan=%s", error)
        raise HTTPException(status_code=422, detail="Jev selected an incompatible UI plan") from error
    return {"plan": plan, "data": await fetch_data(plan), "diagnostics": diagnostics}


@app.post("/api/action")
async def action(body: ActionRequest) -> dict[str, Any]:
    operation = operations.get(body.operationId)
    if not body.confirmed or not operation or not operation.mutates:
        raise HTTPException(status_code=422, detail="Action is not allowed")
    expected = {field.name for field in operation.request_fields}
    if not expected or set(body.input) != expected:
        raise HTTPException(status_code=422, detail="Action input does not match the operation schema")
    logger.info("[ACTION] operation=%s fields=%s", operation.id, len(body.input))
    async with httpx.AsyncClient(base_url=os.environ["SERVICE_BASE_URL"], timeout=15) as client:
        try:
            response = await client.request(operation.method, operation.path, json=body.input)
            response.raise_for_status()
        except httpx.HTTPError as error:
            logger.warning("[ACTION] operation=%s error=%s", operation.id, type(error).__name__)
            raise HTTPException(status_code=502, detail="Connected service rejected the action") from error
    return {"operationId": operation.id, "result": response.json()}
