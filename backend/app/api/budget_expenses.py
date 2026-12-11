from datetime import date, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import Budget, Expense, User
from app.schemas.schemas import (
    BudgetOut,
    BudgetSummaryOut,
    BudgetUpdate,
    ExpenseCreate,
    ExpenseOut,
)

budget_router = APIRouter(prefix="/api/budget", tags=["Budget Management"])
expenses_router = APIRouter(prefix="/api/expenses", tags=["Expense Tracking"])


def _get_or_create_budget(db: Session, user_id: int) -> Budget:
    budget = db.query(Budget).filter(Budget.user_id == user_id).first()
    if not budget:
        budget = Budget(user_id=user_id, daily_limit_inr=200.0, monthly_limit_inr=4500.0, warning_threshold_pct=80.0)
        db.add(budget)
        db.commit()
        db.refresh(budget)
    return budget


@budget_router.get("", response_model=BudgetOut)
def get_budget(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the authenticated user's daily and monthly travel budget limits."""
    return _get_or_create_budget(db, current_user.id)


@budget_router.post("", response_model=BudgetOut)
def upsert_budget(
    payload: BudgetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create or update daily and monthly budget limits for the authenticated user."""
    budget = _get_or_create_budget(db, current_user.id)
    budget.daily_limit_inr = round(payload.daily_limit_inr, 2)
    budget.monthly_limit_inr = round(payload.monthly_limit_inr, 2)
    budget.warning_threshold_pct = round(payload.warning_threshold_pct, 1)
    db.commit()
    db.refresh(budget)
    return budget


@budget_router.get("/summary", response_model=BudgetSummaryOut)
def get_budget_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return spending totals, remaining balances, utilization %, warnings, and daily chart trend."""
    budget = _get_or_create_budget(db, current_user.id)
    today = date.today()
    month_start = today.replace(day=1)

    month_expenses = (
        db.query(Expense)
        .filter(
            Expense.user_id == current_user.id,
            Expense.expense_date >= month_start,
            Expense.expense_date <= today,
        )
        .all()
    )

    today_spent = round(sum(e.amount_inr for e in month_expenses if e.expense_date == today), 2)
    month_spent = round(sum(e.amount_inr for e in month_expenses), 2)

    breakdown = {"metro": 0.0, "bus": 0.0, "bike": 0.0}
    daily_map = {}
    for e in month_expenses:
        mode = e.transport_type if e.transport_type in breakdown else "bike"
        breakdown[mode] = round(breakdown[mode] + e.amount_inr, 2)
        key = e.expense_date.isoformat()
        daily_map[key] = round(daily_map.get(key, 0.0) + e.amount_inr, 2)

    # Last 14 days trend for Chart.js
    daily_trend = []
    for offset in range(13, -1, -1):
        d = today - timedelta(days=offset)
        key = d.isoformat()
        daily_trend.append({"date": key, "amount_inr": daily_map.get(key, 0.0)})

    daily_pct = round((today_spent / budget.daily_limit_inr) * 100, 1) if budget.daily_limit_inr > 0 else 0.0
    monthly_pct = round((month_spent / budget.monthly_limit_inr) * 100, 1) if budget.monthly_limit_inr > 0 else 0.0

    return BudgetSummaryOut(
        daily_limit_inr=budget.daily_limit_inr,
        monthly_limit_inr=budget.monthly_limit_inr,
        warning_threshold_pct=budget.warning_threshold_pct,
        today_spent_inr=today_spent,
        month_spent_inr=month_spent,
        daily_remaining_inr=round(budget.daily_limit_inr - today_spent, 2),
        monthly_remaining_inr=round(budget.monthly_limit_inr - month_spent, 2),
        daily_utilization_pct=daily_pct,
        monthly_utilization_pct=monthly_pct,
        daily_warning=daily_pct >= budget.warning_threshold_pct and budget.daily_limit_inr > 0,
        monthly_warning=monthly_pct >= budget.warning_threshold_pct and budget.monthly_limit_inr > 0,
        daily_exceeded=today_spent > budget.daily_limit_inr and budget.daily_limit_inr > 0,
        monthly_exceeded=month_spent > budget.monthly_limit_inr and budget.monthly_limit_inr > 0,
        breakdown_by_mode=breakdown,
        daily_trend=daily_trend,
    )


@expenses_router.post("", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
def create_expense(
    payload: ExpenseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Record a metro, bus, or bike petrol expense for the authenticated user."""
    expense = Expense(
        user_id=current_user.id,
        transport_type=payload.transport_type,
        amount_inr=round(payload.amount_inr, 2),
        expense_date=payload.expense_date or date.today(),
        source=payload.source.strip() if payload.source else None,
        destination=payload.destination.strip() if payload.destination else None,
        distance_km=payload.distance_km,
        fuel_litres=payload.fuel_litres,
        petrol_price_per_litre=payload.petrol_price_per_litre,
        mileage_used_kmpl=payload.mileage_used_kmpl,
        notes=payload.notes.strip() if payload.notes else None,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@expenses_router.get("", response_model=List[ExpenseOut])
def list_expenses(
    transport_type: Optional[str] = Query(default=None),
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List personal travel expenses for the authenticated user."""
    query = db.query(Expense).filter(Expense.user_id == current_user.id)
    if transport_type:
        query = query.filter(Expense.transport_type == transport_type.strip().lower())
    if start_date:
        query = query.filter(Expense.expense_date >= start_date)
    if end_date:
        query = query.filter(Expense.expense_date <= end_date)
    return query.order_by(Expense.expense_date.desc(), Expense.id.desc()).all()


@expenses_router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete an expense belonging to the authenticated user."""
    expense = (
        db.query(Expense)
        .filter(Expense.id == expense_id, Expense.user_id == current_user.id)
        .first()
    )
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found.")
    db.delete(expense)
    db.commit()
    return None
