from fastapi import FastAPI
from pydantic import BaseModel

from custom_jev_ui.catalog import candidates, parse_openapi
from custom_jev_ui.planner import parameter_options, sort_options


def test_unrelated_service_uses_the_same_catalog_path() -> None:
    service = FastAPI(title="Library Service")

    class Book(BaseModel):
        title: str
        pages: int

    @service.get("/books", response_model=list[Book], operation_id="listBooks")
    def list_books() -> list[Book]:
        return []

    @service.post("/books", response_model=Book, operation_id="createBook")
    def create_book(book: Book) -> Book:
        return book

    operations = parse_openapi(service.openapi())
    available = candidates(operations)
    assert {operation.id for operation in operations.values()} == {"listBooks", "createBook"}
    assert any(candidate.component == "table" and candidate.operation_id == "listBooks" for candidate in available)
    assert any(candidate.component == "form" and candidate.operation_id == "createBook" for candidate in available)
    assert operations["createBook"].request_fields[0].name == "title"


def test_literal_time_window_is_a_parameter_candidate() -> None:
    operations = parse_openapi(_toy_openapi())
    days = next(parameter for parameter in operations["getSpendingTrend"].parameters if parameter.name == "days")
    assert parameter_options(days, "Show the last 50 days")["request_number"][0] == 50


def _toy_openapi() -> dict:
    from custom_jev_ui.toy_api import app

    return app.openapi()


def test_currency_metadata_comes_from_the_schema() -> None:
    fields = {field.name: field.currency for field in parse_openapi(_toy_openapi())["listTransactions"].fields}
    assert fields["amount"] == "USD"
    assert fields["date"] is None


def test_sort_options_cover_orderable_fields_only() -> None:
    options = sort_options(parse_openapi(_toy_openapi())["listTransactions"])
    assert options["amount_desc"][0] == {"field": "amount", "direction": "desc"}
    assert options["service"][0] is None
    assert not any(name.startswith(("merchant", "category")) for name in options)
