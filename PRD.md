# Custom Jev UI — Product Requirements

## Product goal

Let a service owner connect an existing backend and offer users a professional interface assembled at runtime around what they ask to do. A user can keep chatting and the interface can add, remove, or rearrange components while preserving compatible unfinished work. Jev makes the selection decisions; the product owns the components, API execution, validation, and rendering.

The deliverable is a production-grade, service-agnostic product. A toy analytics backend is its first integration and acceptance fixture. Its endpoints, data model, prompts, and UI needs must not be hardcoded into the product. Authentication, per-user authorization, and voice input are intentionally deferred.

## Users and jobs

| User | Job |
| --- | --- |
| Service owner | Supply an API description and one-time connection settings without rewriting backend code or building a frontend. |
| End user | State a goal in natural language, inspect the resulting data and controls, then refine the interface through follow-up requests. |

## Core experience

1. The visitor opens a polished starting screen with text chat and a clear way to discover what the connected service can do. Testing assumes the user is already authenticated.
2. The user asks, for example, “Show my transactions from the last 50 days.”
3. Jev evaluates the request against available components and API operations. The product composes its typed decisions into a validated UI Plan, fetches data, and renders the selected layout.
4. The user asks, “Also show spending trends by category.” The existing useful view remains where appropriate; the page gains or replaces components according to Jev's new decisions.
5. The user can edit a filter or form, ask another question, and retain compatible unfinished values.
6. If Jev selects a data-changing operation, the interface may present the corresponding control, but the operation runs only after an explicit user action.

“Adaptive” means selected in response to the user's goal; the interface should not vary at random for identical circumstances.

## Test service and scenarios

Use a deterministic toy personal-finance analytics API with realistic sample transactions, categories, merchants, and dates. It exposes an OpenAPI description and contains no real financial or personal data. It is a test service, not a special case in the planner, renderer, or component registry. A second unrelated OpenAPI fixture should be used in automated acceptance tests to catch domain-specific assumptions.

The demo should support at least these journeys:

| Request | Expected capability |
| --- | --- |
| “Show my recent transactions.” | A useful tabular or list view with relevant fields. |
| “What did I spend over the last 50 days?” | A summary with the requested date range applied. |
| “Also show the trend by category.” | A chart and related controls added to the current experience. |
| “Focus on restaurants and compare weeks.” | The UI revises filters, grouping, and layout while preserving useful existing state. |
| “Show my orders.” when no order operation exists | A clear unsupported request response; no invented data or API call. |

The component catalog is a product capability, not a toy-demo subset. It must cover the professional UI patterns below as composable modules, with a documented extension path for domain-specific components. “Every component” is treated as comprehensive coverage of useful component families plus extensibility, since no finite list can cover every future domain widget.

| Family | Required component capabilities |
| --- | --- |
| Structure and navigation | Page sections, cards, tabs, accordions, split views, sidebars, breadcrumbs, menus, drawers, dialogs, and responsive grid/container primitives. |
| Data display | Tables with sort/filter/pagination/selection, lists, detail views, key-value panels, metric cards, timelines, activity feeds, status/badge displays, and document/file views where the API exposes them. |
| Visualization | Line, bar, area, scatter, pie/donut, histogram, heatmap, comparison, and time-series views; legends, tooltips, units, empty states, and accessible summaries. Additional chart types use the same registry contract. |
| Input and actions | Search, date and date-range controls, numeric/text/select/multiselect filters, forms generated from supported schemas, validation, action buttons, confirmations, and progress indicators. |
| Feedback and utility | Loading/skeleton, error, empty, unsupported, clarification, notifications, help/discovery, and export/download surfaces when supported by the service. |

Components must declare data-shape requirements, supported interactions, accessibility behavior, and layout constraints. The product must add components without custom planner branches for each one.

## Requirements

| ID | Requirement |
| --- | --- |
| P1 | Jev decides the page shell, navigation, header, chat placement, visual token set, content composition, approved data or presentation components, their order, prominence, width/height class, and compatible API operations/fields. The application composes and validates the resulting plan. |
| P2 | Layout regions are created from the plan at runtime. There are no fixed page templates or preassigned slots. The renderer may translate chosen size classes into safe responsive geometry. |
| P3 | The user can issue follow-up requests that add to, replace, or refine the current plan. The current request and prior plan are available as decision context. |
| P4 | Compatible unsaved input and filter state survive replanning. Removed components do not silently submit data. |
| P5 | Read operations selected by the plan fetch data automatically. Data-changing operations require an explicit user action and are never executed merely by generating a plan. |
| P6 | Only operations in the approved catalog may run. Required parameters must be resolved and validated before a call. Unsupported requests produce an honest UI state. |
| P7 | Jev calls use the official TypeSafe SDK and `jev-latest`, with `TYPESAFE_API_KEY` kept server-side. The demo must record whether a live call actually succeeded. |
| P8 | A standard OpenAPI description is parsed into a service-neutral operation catalog. When business meaning is missing, a documented service-owner metadata extension may supply it; there are no toy-only annotations or route mappings. |
| P9 | A service owner can connect an existing backend through one-time setup without changing its code. The toy backend goes through that exact onboarding path. |
| P10 | The interface works on desktop and mobile and supports keyboard and screen-reader use, loading/partial/empty/unsupported/error states, and accessible charts and controls. |
| P11 | The product accepts text requests through an Experience Request contract that can later accept speech-to-text output without changing planning semantics. Voice input itself is deferred. |
| P12 | The platform handles pagination, bounded data fetching, filtering, sorting, long lists, API failures, retries, and cancellation without freezing or losing the user's current experience. |
| P13 | API execution is isolated behind an allowlisted connector. The product validates operations, hosts, parameters, response size, and mutations before execution. |
| P14 | The component registry and plan schema support new domains and domain-specific components without altering core planner logic. |
| P15 | Planner decisions, model version, validation results, API execution, latency, and UI failures are observable without exposing credentials or sensitive data in logs. |

## Acceptance criteria

- A live Jev call changes the plan for at least three distinct prompts; logs or a development inspector make the model's typed decisions visible. No mocked Jev call is used for the end-to-end acceptance path.
- Prompts requesting different design directions visibly change the complete page shell, visual tokens, and content composition, not merely the data inside fixed cards.
- A presentation-oriented request can produce an experience without inventing a backend operation, using approved modules such as hero, feature grid, pricing, testimonial, media, carousel, FAQ, CTA, and footer.
- Follow-up prompts visibly reconfigure the existing page instead of replacing it with a canned response page.
- At least one request selects multiple components and makes the corresponding toy API calls.
- A requested time window such as 50 days is passed to the right API operation and reflected in the displayed result.
- An unfinished input survives a compatible layout change.
- A request for a nonexistent operation never causes a guessed API call or fabricated data.
- The same onboarding, catalog, planning, validation, execution, and rendering path works with the finance test service and an unrelated OpenAPI fixture; there are no finance-specific conditionals in platform code.
- The required component families are present in the registry, documented, and exercised through representative fixtures and interaction tests, even where the finance service does not need every component.
- Text requests drive the full planning path; the request contract does not depend on the input device.
- Tests cover OpenAPI import, plan validation, operation/parameter selection, responsive layout, accessibility, pagination/data bounds, mutation gating, error recovery, and state preservation. Browser checks cover the end-to-end journeys above.
- The project starts from documented Docker Compose commands using sample data and an environment variable for the TypeSafe key. Secrets remain outside version control. The observed end-to-end latency is measured and reported rather than assumed from Jev's speed.

## Deferred areas and inherent constraints

- Authentication and per-user authorization are deferred by request. Testing assumes an authenticated user and sample data. The product cannot be used with real sensitive accounts until that work is completed; this does not relax the other architecture, quality, security, or usability requirements.
- Voice input is deferred by request. A later speech-to-text adapter can submit through the same Experience Request contract.
- OpenAPI descriptions differ in quality. The product must validate what it can infer, expose ambiguities during onboarding, and accept structured owner metadata when needed. It must never claim to support an operation whose meaning or data shape it cannot establish.
- Jev does not generate component code, arbitrary executable scripts, SQL, or new backend endpoints. These are model and trust-boundary constraints, not prototype shortcuts.
- The toy finance service validates the platform. It does not limit the platform to finance, analytics, or a fixed set of example prompts.

## Open product questions

1. What minimal semantic metadata must a service owner provide when OpenAPI descriptions are insufficient for business meaning, aggregation, or visualization?
2. Should a follow-up request that appears to change tasks replace the current UI automatically or ask the user first?
3. What latency, cost, and quality targets are acceptable after the first integration is measured?
4. How should end-user identity and authorization reach backend calls? Deferred by request.

## Source notes

- [TypeSafe System One](https://docs.typesafe.ai/concepts/system-one): Jev returns typed decisions and probabilities rather than prose or code.
- [TypeSafe primitives](https://docs.typesafe.ai/primitives): Choice, Score, and Noul questions are independent within a request and can be batched.
- [OpenAPI 3.1 specification](https://spec.openapis.org/oas/v3.1.1.html): operations, parameters, response schemas, and security schemes can be described in a standard document.
