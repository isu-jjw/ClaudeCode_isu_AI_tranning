import json
from pathlib import Path
from typing import Optional

DATA_FILE = Path(__file__).parent.parent / "data" / "expenses.json"


def load_expenses() -> list:
    if not DATA_FILE.exists():
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_all(expenses: list) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(expenses, f, ensure_ascii=False, indent=2)


def save_expense(expense: dict) -> dict:
    expenses = load_expenses()
    expenses.append(expense)
    _save_all(expenses)
    return expense


def delete_expense(expense_id: str) -> bool:
    expenses = load_expenses()
    filtered = [e for e in expenses if e.get("id") != expense_id]
    if len(filtered) == len(expenses):
        return False
    _save_all(filtered)
    return True


def update_expense(expense_id: str, updates: dict) -> Optional[dict]:
    expenses = load_expenses()
    for i, e in enumerate(expenses):
        if e.get("id") == expense_id:
            expenses[i] = {**e, **updates}
            _save_all(expenses)
            return expenses[i]
    return None
