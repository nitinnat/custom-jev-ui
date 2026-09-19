from dataclasses import dataclass


@dataclass(frozen=True)
class ComponentSpec:
    id: str
    response_kind: str
    x_kind: str | None = None
    y_kind: str | None = None
    mutation: bool = False


COMPONENTS = (
    ComponentSpec("table", "array"),
    ComponentSpec("list", "array"),
    ComponentSpec("cards", "array"),
    ComponentSpec("timeline", "array", "date"),
    ComponentSpec("line-chart", "array", "date", "number"),
    ComponentSpec("area-chart", "array", "date", "number"),
    ComponentSpec("bar-chart", "array", "date", "number"),
    ComponentSpec("bar-chart", "array", "string", "number"),
    ComponentSpec("donut-chart", "array", "string", "number"),
    ComponentSpec("radial-chart", "array", "string", "number"),
    ComponentSpec("detail", "object"),
    ComponentSpec("metrics", "object", y_kind="number"),
    ComponentSpec("form", "object", mutation=True),
)

PRESENTATION_COMPONENTS = (
    ComponentSpec("mega-nav", "presentation"),
    ComponentSpec("hero", "presentation"),
    ComponentSpec("announcement", "presentation"),
    ComponentSpec("feature-grid", "presentation"),
    ComponentSpec("logo-cloud", "presentation"),
    ComponentSpec("stat-strip", "presentation"),
    ComponentSpec("testimonial", "presentation"),
    ComponentSpec("pricing-table", "presentation"),
    ComponentSpec("comparison-table", "presentation"),
    ComponentSpec("media-panel", "presentation"),
    ComponentSpec("article-grid", "presentation"),
    ComponentSpec("carousel", "presentation"),
    ComponentSpec("steps", "presentation"),
    ComponentSpec("faq", "presentation"),
    ComponentSpec("cta-banner", "presentation"),
    ComponentSpec("footer", "presentation"),
)
