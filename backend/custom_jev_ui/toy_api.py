from datetime import date, timedelta
from typing import Annotated, Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Sample Finance Service", version="1.0.0")

Category = Literal["Groceries", "Dining", "Travel", "Shopping", "Utilities"]
Money = Annotated[float, Field(json_schema_extra={"x-currency": "USD"})]
CATEGORIES: tuple[Category, ...] = ("Groceries", "Dining", "Travel", "Shopping", "Utilities")
MERCHANTS = ("Market", "Cafe", "Transit", "Store", "Power")


class Transaction(BaseModel):
    id: str
    date: date
    merchant: str
    category: Category
    amount: Money


class Summary(BaseModel):
    total: Money
    average: Money
    count: int
    period_days: int


class TrendPoint(BaseModel):
    date: date
    amount: Money


class CategoryTotal(BaseModel):
    category: Category
    amount: Money


class NoteInput(BaseModel):
    text: str


class Note(NoteInput):
    id: int


NOTES: list[Note] = []


def sample_transactions() -> list[Transaction]:
    today = date.today()
    return [
        Transaction(
            id=f"tx-{index + 1:03d}",
            date=today - timedelta(days=index),
            merchant=MERCHANTS[index % len(MERCHANTS)],
            category=CATEGORIES[index % len(CATEGORIES)],
            amount=round(12 + (index * 17 % 73) + (index % 4) * 0.37, 2),
        )
        for index in range(120)
    ]


def selected(days: int, category: Category | None) -> list[Transaction]:
    cutoff = date.today() - timedelta(days=days - 1)
    return [
        transaction
        for transaction in sample_transactions()
        if transaction.date >= cutoff and (category is None or transaction.category == category)
    ]


@app.get("/transactions", response_model=list[Transaction], operation_id="listTransactions", summary="Recent transactions")
def list_transactions(days: int = 30, category: Category | None = None) -> list[Transaction]:
    """List recent transactions with optional category and period filters."""
    return selected(days, category)


@app.get("/summary", response_model=Summary, operation_id="getSpendingSummary", summary="Spending overview")
def get_summary(days: int = 30, category: Category | None = None) -> Summary:
    """Get total, average, and count of spending in a period."""
    transactions = selected(days, category)
    total = round(sum(item.amount for item in transactions), 2)
    return Summary(total=total, average=round(total / len(transactions), 2) if transactions else 0, count=len(transactions), period_days=days)


@app.get("/trend", response_model=list[TrendPoint], operation_id="getSpendingTrend", summary="Daily spending")
def get_trend(days: int = 30, category: Category | None = None) -> list[TrendPoint]:
    """Get daily spending amounts for a period, suitable for a time-series chart."""
    return [TrendPoint(date=item.date, amount=item.amount) for item in reversed(selected(days, category))]


@app.get("/categories", response_model=list[CategoryTotal], operation_id="getCategorySpending", summary="Spending by category")
def get_categories(days: int = 30) -> list[CategoryTotal]:
    """Get spending totals grouped by category for a period."""
    transactions = selected(days, None)
    return [
        CategoryTotal(category=category, amount=round(sum(item.amount for item in transactions if item.category == category), 2))
        for category in CATEGORIES
    ]


@app.post("/notes", response_model=Note, operation_id="createNote", summary="Create a note")
def create_note(input: NoteInput) -> Note:
    """Create a short note after an explicit user action."""
    note = Note(id=len(NOTES) + 1, text=input.text)
    NOTES.append(note)
    return note
