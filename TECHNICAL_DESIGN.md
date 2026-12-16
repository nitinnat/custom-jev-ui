# Custom Jev UI — Technical Design

## Status and handoff

Design for a production-grade, service-agnostic product. The running implementation covers a subset of this design; see [IMPLEMENTATION_LOG.md](./IMPLEMENTATION_LOG.md) for verified behavior and remaining gaps. A toy finance API is the first connected test service; it uses the same catalog and runtime path as other services. Authentication, per-user authorization, and voice input are intentionally deferred.

Read [CONTEXT.md](./CONTEXT.md) for canonical terms and [PRD.md](./PRD.md) for acceptance criteria.

## Architectural boundary

Jev is a decision service. It does not emit HTML, JSX, prose, an arbitrary JSON plan, executable code, or new UI components. The planner asks Jev constrained Choice, Score, and Noul questions. Application code composes the typed answers into a UI Plan, validates that plan against catalogs and schemas, executes approved read operations, and renders approved components. A data-changing operation is executed only after a user action.

This split follows [TypeSafe's System One description](https://docs.typesafe.ai/concepts/system-one) and [primitives guide](https://docs.typesafe.ai/primitives). Questions in one call are independent and evaluated against the same state. Batch independent judgments; use another call only when its available choices depend on earlier answers. Avoid promising a specific response time until measured end to end.

## Proposed local system

```mermaid
flowchart LR
  Browser[React UI: text chat] -->|request + current plan + working state| Planner[FastAPI planner]
  Planner --> Catalog[Service-neutral operation and component catalogs]
  Planner -->|typed questions| Jev[TypeSafe Jev]
  Jev -->|typed answers| Planner
  Planner --> Validator[Plan validator]
  Validator --> Executor[Approved API connector]
  Executor --> Service[Connected backend service]
  Validator -->|validated plan| Browser
  Executor -->|component data| Browser
  Service -->|OpenAPI document| Catalog
```

Use Docker Compose for the local product stack and the connected toy API. The implementation uses React with Tailwind CSS and Python/FastAPI with Poetry. The planner container alone receives `TYPESAFE_API_KEY`. The frontend never receives that key or calls TypeSafe directly. Do not commit a real `.env`.

### Boundaries

- **Connected service:** any service onboarded through the supported OpenAPI path. The toy finance API supplies deterministic sample data, generated OpenAPI, read operations, and safe sample mutations; it receives no special handling in platform code.
- **Service onboarding and catalog loader:** validates the document, base URL, operation IDs, parameter/response schemas, descriptions, declared security information, and server references. It creates a service-scoped approved operation catalog. A documented owner-supplied metadata extension can identify measures, dimensions, dates, units, labels, and operation effects when the standard description is insufficient. Unresolved ambiguity is reported to the owner rather than guessed.
- **Component registry:** contains professional UI components across structure/navigation, data display, visualization, input/actions, and feedback/utilities. Each component declares accepted data shapes, binding rules, interactions, layout limits, and accessibility behavior. Domain-specific packages can register additional components through the same contract.
- **Planner:** prepares a compact state from the latest request, relevant conversation context, current plan, available operations, component capabilities, viewport class, and candidate parameter values. It asks Jev focused questions and composes a new plan.
- **Validator/connector:** checks service and operation IDs, component compatibility, field references, parameter sources and types, read/write policy, allowed hosts, response size, and resource limits. It calls only cataloged operations against configured service endpoints.
- **Renderer:** maps validated plan nodes to registered React components, lays them out responsively, and keeps transient working state separate from the plan. The request contract is input-device agnostic so a future speech adapter can use it.

## Plan contract

Treat the plan as a versioned, declarative application artifact. A representative shape is:

```json
{
  "version": 2,
  "revision": 4,
  "design": {"palette": "ocean", "appearance": "dark", "density": "compact", "surface": "outlined"},
  "shell": {"navigation": "rail", "header": "compact", "composer": "dock", "composition": "tabs"},
  "components": [
    {
      "id": "spend-trend",
      "type": "line-chart",
      "title": "Spending trend",
      "operationId": "getSpendingTrend",
      "parameters": {"days": {"source": "request", "value": 50}},
      "fields": {"x": "date", "y": "amount"},
      "layout": {"order": 1, "width": "full", "height": "medium"},
      "treatment": "explore"
    }
  ]
}
```

This is an example contract for the app to produce, not a format Jev writes directly. The real schema also identifies the connected service, data pagination/cursor contract, interaction bindings, loading/error behavior, and plan provenance. Jev selects the component, operation, fields, position, and size from bounded candidates. Code creates IDs, checks compatibility, turns size classes into CSS grid spans, and applies mobile stacking and accessibility constraints. Slots emerge from the chosen component list and layout attributes; there is no fixed slot map or page template. Stable semantic IDs let the renderer retain compatible component state across revisions. Version the schema and provide migrations before changing deployed plan formats.

Visual decisions are bounded catalog values. The renderer maps them to Tailwind classes and CSS custom properties. shadcn/ui supplies modular accessible primitives; semantic components bind those primitives to approved service data or to a presentation module contract. Presentation modules use the reserved `__presentation__` operation binding, return no backend data, and never cause a service request. Installing a primitive does not make it an eligible Jev content component until its binding contract is registered and tested.

Working State lives outside the plan: draft form values, active filters, selections, and pending user actions. On revision, retain state when a component remains semantically compatible; preserve a removed component's unfinished draft for the session where practical, and never auto-submit it. The planner receives a compact summary of relevant working state, not raw sensitive data by default.

## Jev decision procedure

1. **Candidate generation in code.** Parse the connected service's definition and optional owner metadata into operation candidates. Enumerate registered components compatible with each candidate's data shape. Extract literal values in the user request, such as “50 days,” with deterministic parsing and make them typed parameter candidates. If a needed value cannot be resolved, the UI asks for it through a control. Jev cannot invent arbitrary numeric values or new operation IDs.
2. **First batched call.** Put the latest request, concise prior plan, and catalog summaries in the state. Ask independent relevance questions for operation/use-case candidates and components; ask whether the request adds to, refines, or replaces the current experience; ask about the intended information emphasis. Use Noul or Choice only where the answer space fits. Include `none` options when candidates may be insufficient.
3. **Dependent selection.** Once relevant operations and components are known, ask bounded Choice questions for each component's operation and compatible fields, plus Choice/Score questions for width, height, and relative priority/order. Questions sharing the same state should be sent together. A second call is justified here only if the chosen operations determine the field choices. Do not simulate dependency by assuming one answer in a batch becomes context for another.
4. **Compose and validate.** Convert answers into plan nodes. Reject incompatible pairings and missing parameters. Apply explicit, documented conflict rules when Jev judgments disagree, and show an unsupported or clarification state when no valid plan remains. Do not silently substitute an unrelated operation.
5. **Execute and render.** Fetch selected read operations, normalize responses with schema-aware adapters, and send plan plus component data to the UI. Mutations remain unexecuted until the user activates a control and the server validates the operation and inputs again.

Question wording and candidate descriptions are part of the product's decision quality. Keep individual Jev questions narrow and observable. Record the question set and chosen answers in a development inspector; keep API keys and sensitive payloads out of logs. Store the returned versioned model ID, request ID, decision latency, plan validation outcome, and API timing so behavior can be reproduced. The [Python SDK usage guide](https://docs.typesafe.ai/sdk/python/usage) documents `AsyncTypeSafeClient`, `TYPESAFE_API_KEY`, model selection, and SDK logging behavior. Use `jev-latest` initially; consider pinning a version after quality evaluation because the alias can move ([models](https://docs.typesafe.ai/models)).

## API integration and parameter rules

- Import a standard OpenAPI document through one onboarding path for every service. Use the toy finance API's generated document and an unrelated fixture through that path. Do not add prompt, route, schema, component, or decision rules keyed to the finance domain.
- The service owner supplies a base URL and, later, authentication configuration. One-time configuration is acceptable; backend source changes are not required for the intended product.
- Permit only registered operation IDs and declared parameter names. Derive request URLs and payload shapes from the catalog, never from free-form model output.
- Prefer operations with explicit descriptions and structured response schemas. Ambiguous business meaning must be flagged during onboarding or supplemented by the standard owner-supplied metadata extension; OpenAPI alone does not guarantee that a field called `amount` means spend, revenue, or balance.
- Candidate value sources may include the user's literal request, existing filters, a selected record, or a default declared by the service owner. Validate types and ranges before execution. For “last 50 days,” code resolves the number and calculates dates; Jev decides that the date filter and compatible operation are relevant.
- Do not synthesize joins, aggregations, or endpoint behavior the service does not expose. If the backend lacks an operation needed for a chart, render a clear unsupported state or use an explicitly approved client-side transform with a documented data-size bound.
- Treat pagination, sorting, filtering, cancellation, retries, timeouts, and bounded response handling as connector behavior, not finance-specific UI logic. Support multiple service connections and scoped operation IDs in the catalogs even if the first experience uses one service.
- Validate service URLs and referenced hosts at onboarding and execution so an imported document cannot direct the connector to arbitrary internal hosts. Limit payload size and sanitize service-provided labels/content before rendering.
- Classify mutating operations conservatively using method, declared effects, and service-owner policy. Require a visible user action and server-side revalidation for every mutation. Ambiguous operation effects block automatic execution and must be resolved during onboarding. Per-user authorization remains deferred.

## Frontend behavior

The initial screen should be visually complete before planning: text chat entry, capability discovery, and an empty canvas that explains what can be requested. After a request, render from the plan through the component registry. Use a responsive grid whose children and spans come from plan nodes. Handle loading, partial data, empty result, API error, unsupported intent, and low-confidence/ambiguous choices without fabricating data. Keep chat history visible enough for the user to understand why the page changed.

Build the full component families specified in the PRD as reusable registry modules. The finance service will naturally exercise some more than others; representative fixtures and interaction tests must exercise the rest. All modules declare their supported data shapes, parameter and action bindings, responsive limits, and accessibility contract. Registering another module must not require a finance-specific or component-name-specific planner branch. The registry is extensible because no finite built-in set can represent every future domain widget.

## Verification plan for the coding session

1. Start the product and toy service through Docker Compose; verify OpenAPI onboarding and data calls through the generic connector.
2. Make an actual SDK call using `TYPESAFE_API_KEY` and `jev-latest`; record whether it succeeds, the resolved model ID, and the returned typed answer. A mock cannot satisfy this check.
3. Test catalog import using both the finance service and an unrelated OpenAPI fixture. Test candidate generation, plan validation, API parameter binding, pagination, data bounds, mutation gating, and working-state reconciliation with targeted tests.
4. Exercise the PRD's text prompt sequence in a browser. Confirm that the plan and actual network calls change, the 50-day filter reaches the toy API, and the layout responds on narrow screens.
5. Run an unsupported request and an API failure. Confirm that neither produces a guessed call, fabricated data, or an unusable page.
6. Check keyboard navigation, focus management, screen-reader labels, accessible chart summaries, and representative components in each PRD catalog family.
7. Measure Jev, planner, API, and browser render timings separately on several requests. Use those observations to decide whether an extra Jev round trip or speculative batching is worthwhile. Record failures, model versions, and plan validation outcomes without exposing secrets or personal data.

## Deferred design work

Authentication, per-user authorization, and voice input are intentionally deferred by the user. Testing assumes an authenticated user and local sample data. Before connecting real sensitive accounts, design token custody, scope enforcement, tenant isolation, and the service's identity integration. A future speech-to-text adapter should feed the existing Experience Request contract; Jev accepts text, not audio. The connector's host restrictions, input validation, mutation gating, observability, data bounds, and other non-authentication safeguards are part of this design. The product is not ready for real sensitive accounts until the deferred authentication work is completed.

## Decisions to revisit after the demo

- Whether Jev's selected layout attributes yield enough variety without free-form coordinates; compare actual outputs against user requests.
- Whether the two-stage Jev procedure is necessary for the demo catalog or one speculative batch suffices.
- Whether response field matching can be inferred reliably from OpenAPI plus minimal annotations.
- How to calibrate uncertainty thresholds; do not choose a fixed threshold without evaluation examples.
- Whether the component catalog and plan schema need a plugin extension mechanism for domain-specific widgets.
