from datetime import date
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.expense_store import (
    load_expenses,
    save_expense,
    delete_expense,
    update_expense,
)

router = APIRouter()


class ExpenseUpdate(BaseModel):
    store_name: Optional[str] = None
    receipt_date: Optional[str] = None
    receipt_time: Optional[str] = None
    category: Optional[str] = None
    items: Optional[list] = None
    subtotal: Optional[float] = None
    discount: Optional[float] = None
    tax: Optional[float] = None
    total_amount: Optional[float] = None
    payment_method: Optional[str] = None


@router.get("/expenses")
def get_expenses(from_date: Optional[str] = None, to_date: Optional[str] = None):
    expenses = load_expenses()

    if from_date:
        expenses = [e for e in expenses if e.get("receipt_date", "") >= from_date]
    if to_date:
        expenses = [e for e in expenses if e.get("receipt_date", "") <= to_date]

    return expenses


@router.delete("/expenses/{expense_id}")
def remove_expense(expense_id: str):
    deleted = delete_expense(expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="해당 지출 항목을 찾을 수 없습니다.")
    return {"message": "삭제되었습니다.", "id": expense_id}


@router.put("/expenses/{expense_id}")
def edit_expense(expense_id: str, body: ExpenseUpdate):
    updated = update_expense(expense_id, body.model_dump(exclude_none=True))
    if not updated:
        raise HTTPException(status_code=404, detail="해당 지출 항목을 찾을 수 없습니다.")
    return updated


@router.get("/summary")
def get_summary(month: Optional[str] = None):
    expenses = load_expenses()

    if month:
        expenses = [e for e in expenses if e.get("receipt_date", "").startswith(month)]

    total = sum(e.get("total_amount", 0) for e in expenses)

    from datetime import datetime
    current_month = datetime.now().strftime("%Y-%m")
    this_month_expenses = [
        e for e in expenses if e.get("receipt_date", "").startswith(current_month)
    ]
    this_month_total = sum(e.get("total_amount", 0) for e in this_month_expenses)

    category_totals: dict = {}
    for e in expenses:
        cat = e.get("category", "기타")
        category_totals[cat] = category_totals.get(cat, 0) + e.get("total_amount", 0)

    return {
        "total": total,
        "this_month_total": this_month_total,
        "category_totals": category_totals,
        "count": len(expenses),
    }
