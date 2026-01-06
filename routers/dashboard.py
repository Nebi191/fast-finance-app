from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, and_
import models, schemas, auth_utils
from database import get_db
from datetime import datetime

router = APIRouter(prefix="/dashboard", tags=["Dashboard (cockpit)"])

@router.get("/", response_model=schemas.DashboardData)
async def get_dashboard_data(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    now = datetime.now()
    first_day_of_month = datetime(now.year, now.month, 1)
    #  TOTAL BALANCE
    q_balance = select(func.sum(models.Account.balance)).where(
        models.Account.user_id == current_user.id
    )
    res_balance = await db.execute(q_balance)
    total_balance = res_balance.scalar() or 0
    # İNCOME
    q_income = select(func.sum(models.Income.amount)).where(
        models.Income.user_id == current_user.id,
        models.Income.date >= first_day_of_month 
    )
    res_income = await db.execute(q_income)
    monthly_income = res_income.scalar() or 0
    # EXPENSES
    q_expense = select(func.sum(models.Expense.amount)).where(
        models.Expense.user_id == current_user.id,
        models.Expense.date >= first_day_of_month
    )
    res_expense = await db.execute(q_expense)
    monthly_expense = res_expense.scalar() or 0

    # LAST ACTİONS
    q_logs = select(models.AuditLog).where(
        models.AuditLog.user_id == current_user.id
    ).order_by(models.AuditLog.timestamp.desc()).limit(5)

    res_logs = await db.execute(q_logs)
    last_activities = res_logs.scalars().all()

    return {
        "total_balance": total_balance,
        "monthly_income": monthly_income,
        "monthly_expense": monthly_expense,
        "cash_flow": monthly_income - monthly_expense,
        "last_activities": last_activities
    }