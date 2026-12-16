# Custom Jev UI

### Bring the backend. Custom Jev UI will figure out the interface.

![Asking for a finance dashboard, then revising it in conversation](docs/screenshots/demo.gif)

Most backends already know how to do useful things. They can find orders, analyze spending, update records, run reports, or manage an entire business. But giving people a good way to use those capabilities usually means building and maintaining another application by hand.

Custom Jev UI is an open-source experiment built around a simple idea: **if a backend can describe its APIs, it should not need a custom-built interface for every use case.** Point Custom Jev UI at an API specification—starting with OpenAPI—and it turns the available operations into a customizable UI layer.

A user can ask for what they need in plain language: a dashboard, a searchable workspace, a focused record viewer, an action form, or something the product team never thought to prebuild. [TypeSafe Jev](https://typesafe.ai/) chooses from trusted API operations, UI components, layouts, and visual styles. Custom Jev UI validates those choices, fetches the data, and assembles the experience at runtime. The user can keep talking to it, and the interface can keep changing with the conversation.

The long-term goal is straightforward: **give any backend with a useful API specification a rich, adaptable frontend without requiring its team to build one from scratch.**

<table>
<tr>
<td width="50%"><img src="docs/screenshots/revision.jpg" alt="Generated finance overview with category chart, daily trend and transactions table"/><br/><i>"Show me spending by category this quarter with the largest transactions", then "Add a monthly trend chart and make it more compact". Every block is bound to a real operation from the sample service's OpenAPI spec.</i></td>
<td width="50%"><img src="docs/screenshots/explorer.jpg" alt="Dense dark workspace for browsing transactions"/><br/><i>"Show recent transactions in a dense dark workspace with sidebar navigation and record inspection". Same API, a different interface.</i></td>
</tr>
</table>

> [!WARNING]
> **Custom Jev UI is a work in progress.** It is suitable for local experimentation with sample or non-sensitive services. Authentication, end-user authorization, tenant isolation, and several production safeguards are still under development. Do not connect it to sensitive or production systems yet.

## What works today

- Imports operations and response shapes from an OpenAPI document.
- Calls `jev-latest` through the official TypeSafe Python SDK.
- Selects API operations, parameters, UI components, layout, visual tokens, and interaction patterns.
- Renders responsive dashboards, charts, record explorers, forms, and presentation sections.
- Supports conversational revisions that add, replace, or restyle the current interface.
- Preserves compatible draft form state across revisions.
- Requires an explicit click before executing a mutating API operation.
- Rejects unsupported capabilities rather than inventing an endpoint or data.
- Includes a deterministic finance API as a demonstration service.

Jev makes bounded decisions. It does not generate React code, arbitrary CSS, executable scripts, or backend operations. The server composes Jev's typed answers into a plan and validates every component and operation against trusted catalogs.

## Architecture

```mermaid
flowchart LR
  Browser[React client] -->|request and current plan| Planner[FastAPI planner]
  Planner -->|typed questions| Jev[TypeSafe Jev]
  Jev -->|Choice, Score, Noul answers| Planner
  Planner --> Catalog[OpenAPI and component catalogs]
  Planner --> Connector[Validated API connector]
  Connector --> Service[Connected backend]
  Planner -->|validated plan and data| Browser
```

The local stack contains:

- `frontend`: React, Vite, Tailwind CSS, Radix primitives, and Recharts.
- `planner`: FastAPI, the official TypeSafe SDK, plan validation, and API execution.
- `toy-api`: deterministic sample data and OpenAPI for the included demo.

## Quick start

### Requirements

- Docker with Docker Compose
- A TypeSafe API key with access to Jev

### Run the included demo

```bash
git clone https://github.com/nitinnat/custom-jev-ui.git
cd custom-jev-ui
cp .env.example .env
```

Add your key to `.env`:

```dotenv
TYPESAFE_API_KEY=your-typesafe-api-key
```

Start the stack:

```bash
docker compose up -d --build
```

Open [http://localhost:5173](http://localhost:5173).

Useful prompts:

```text
Build an executive finance dashboard with spending KPIs, trends, categories, and recent activity.
```

```text
Show recent transactions in a dense dark workspace with sidebar navigation and record inspection.
```

```text
Create a refined product landing page for this service with a hero, capability grid, product preview, FAQ, CTA, and footer.
```

Stop the environment with:

```bash
docker compose down
```

## Connect another backend

Set the connected service URLs in `.env`:

```dotenv
SERVICE_OPENAPI_URL=http://host.docker.internal:8080/openapi.json
SERVICE_BASE_URL=http://host.docker.internal:8080
```

For another Compose service, use its service name instead of `host.docker.internal`:

```dotenv
SERVICE_OPENAPI_URL=http://inventory-api:8080/openapi.json
SERVICE_BASE_URL=http://inventory-api:8080
```

The service should provide:

- a valid OpenAPI document;
- unique `operationId` values;
- useful operation summaries and descriptions;
- JSON request and response schemas;
- response shapes supported by the current component registry.

Custom Jev UI currently calls the configured base URL without service authentication. Support for service credentials and per-user authorization is planned. Use only local, public, or otherwise non-sensitive test services for now.

## Configuration

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `TYPESAFE_API_KEY` | Yes | — | Server-side credential for TypeSafe Jev. |
| `SERVICE_OPENAPI_URL` | No | `http://toy-api:8001/openapi.json` | OpenAPI document imported by the planner. |
| `SERVICE_BASE_URL` | No | `http://toy-api:8001` | Base URL used for approved service calls. |

Never expose `TYPESAFE_API_KEY` to the frontend or commit a real `.env` file.

## Development

All development and verification commands run through Docker:

```bash
# Build and start the stack
docker compose up -d --build

# Run backend tests
docker compose run --rm --no-deps planner poetry run pytest -q

# Run the frontend production build
docker compose run --rm --no-deps frontend npm run build

# Follow planner logs
docker compose logs -f planner
```

The browser smoke test uses Playwright and makes live Jev calls, so it requires `TYPESAFE_API_KEY`:

```bash
docker run --rm \
  --network custom-jev-ui_default \
  -v "$PWD/frontend/tests:/tests" \
  mcr.microsoft.com/playwright/python:v1.55.0-noble \
  bash -lc 'pip install -q playwright==1.55.0 && python /tests/smoke.py'
```

## Project status

Implemented behavior and verification history are recorded in [IMPLEMENTATION_LOG.md](./IMPLEMENTATION_LOG.md). Product requirements and architecture are documented in [PRD.md](./PRD.md), [TECHNICAL_DESIGN.md](./TECHNICAL_DESIGN.md), and [CONTEXT.md](./CONTEXT.md).

Major work still includes:

- authentication, authorization, and tenant isolation;
- credential handling for connected services;
- a complete service onboarding flow;
- broader component binding contracts and domain packages;
- source-bound marketing content such as pricing and testimonials;
- stronger plan schemas and parameter validation;
- accessibility and cross-browser audits;
- performance budgets, code splitting, observability, and deployment guidance;
- broader automated coverage across unrelated API domains.

See [CONTRIBUTING.md](./CONTRIBUTING.md) for ways to help. Security limitations and reporting guidance are in [SECURITY.md](./SECURITY.md).

## License

Custom Jev UI is available under the [MIT License](./LICENSE).
