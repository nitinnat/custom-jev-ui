# Custom Jev UI

A production-grade, reusable product that assembles a user-facing interface at runtime for an existing backend service, based on a user's request and the operations that service exposes. A toy backend is used to exercise the product, not to define its architecture or feature ceiling.

## Language

**UI Plan**:
A declarative description of the page shell, visual design, content composition, selected components, their runtime layout, and the data each needs for a requested experience.
_Avoid_: Generated UI, Jev-created UI

**Layout**:
A runtime arrangement of components whose structure and sizing are selected for the current request.
_Avoid_: Preconfigured page template

**Slot**:
A region created as part of a Layout, with a selected position and size for a component.

**Component Catalog**:
The broad, extensible set of approved modular UI components available for selection across service domains.

**API Operation Catalog**:
The approved backend operations that a UI Plan may bind to selected components.

**User Action**:
An explicit interaction with a rendered component that authorizes a data-changing API operation.

**Service Definition**:
The description of a backend service's available operations, data shapes, and access requirements supplied to the product.

**Service Setup**:
The one-time configuration supplied by a service owner to connect an existing backend, including its API description, base URL, and authentication details.

**Working State**:
The user's unfinished input and ongoing task context preserved while the UI Plan changes.

**Experience Request**:
The user's latest natural-language request to create, extend, or revise the current UI Plan.

## Relationships

- Jev makes the decisions represented by a **UI Plan**; application code assembles the plan from typed decisions, validates it, and renders the selected components.
- Jev decides the **Layout**, including which **Slots** exist, their placement and sizing, and which components from the **Component Catalog** occupy them; there are no fixed page templates or predefined slots.
- Jev selects bounded page-level options for navigation, header, composer position, composition pattern, palette, appearance, density, and surface treatment. The application translates those choices into approved CSS tokens and components, never arbitrary model-generated CSS.
- The Component Catalog includes presentation modules that do not need a backend operation: mega navigation, hero, announcement, feature grid, logo cloud, stat strip, testimonials, pricing and comparison tables, media panel, article grid, carousel, steps, FAQ, CTA banner, and footer. These are selected through the same typed UI Plan and rendered by application code.
- Jev chooses each selected component's API operation from the **API Operation Catalog** and selects where its parameters come from; application code executes the approved operation.
- A data-changing operation selected by Jev executes only after a **User Action**; changing the **UI Plan** alone does not execute it.
- The **API Operation Catalog** is derived from a connected service's **Service Definition**, potentially supplied as an OpenAPI document.
- A service owner completes **Service Setup** once; the product should connect without requiring changes to the backend's code.
- The product and **Component Catalog** are service-agnostic; the toy backend is a test fixture for the full product.
- Revising the **UI Plan** preserves compatible **Working State**, such as values in an unfinished form.
- An **Experience Request** comes through text chat in the first implementation; follow-up requests may add to or revise the current **UI Plan**.
- A **UI Plan** contains component and layout decisions, not component implementations.

## Example dialogue

> **Dev:** "Does Jev build the dashboard?"
> **Domain expert:** "No. Jev decides which existing components belong in the UI Plan and where they go; our code assembles and renders them."
>
> **Dev:** "Can the user ask for a chart next to the table later?"
> **Domain expert:** "Yes. Another Experience Request can revise the UI Plan, including creating or resizing its slots."
>
> **Dev:** "If the user is halfway through a form when the layout changes, do we discard it?"
> **Domain expert:** "No. Keep the Working State when the form still represents the same task."

## Flagged ambiguities

- Earlier, "Slot" meant a predefined position in an approved template. Resolved: slots are determined at runtime by Jev.
- How Jev's typed answers encode slot count, position, and size remains undecided.
- Earlier, a "UI Plan" sounded like a document written directly by Jev. Resolved: Jev supplies constrained decisions, which application code composes into the plan.
- Earlier, "randomly create UI" described adaptive selection, not stochastic behavior.
- OpenAPI is the initial standard input; how much extra business meaning a service owner must supply remains undecided.

## Deferred

- Authentication and per-user authorization are deferred by the user. Testing assumes an authenticated user.
- Voice input is deferred. A future speech-to-text adapter should feed the same **Experience Request** boundary.
- The product must be production-grade in all other respects.
