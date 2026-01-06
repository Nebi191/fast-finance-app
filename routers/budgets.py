from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, and_
import models, schemas, auth_utils
from database import get_db
from typing import List
from datetime import datetime

router = APIRouter(prefix="/budgets", tags=["Budgets"])

@router.post("/", response_model=schemas.BudgetResponse)
async def create_budget(
    budget: schemas.BudgetCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    query = select(models.Budget).where(
        models.Budget.category_id == budget.category_id,
        models.Budget.user_id == current_user.id,
        models.Budget.month == budget.month,
        models.Budget.year == budget.year
    )
    result = await db.execute(query)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="For this category, already have budget plan.")
    
    new_budget = models.Budget(**budget.model_dump(), user_id=current_user.id)
    db.add(new_budget)
    await db.commit()
    await db.refresh(new_budget)
    return new_budget


@router.get("/status", response_model=List[schemas.BudgetStatus])
async def get_budget_status(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    budgets_query = select(models.Budget).where(
        models.Budget.user_id == current_user.id,
        models.Budget.month == current_month,
        models.Budget.year == current_year
    )
    result = await db.execute(budgets_query)
    
    # DÜZELTME 1: .all() parantezleri eklendi!
    budgets = result.scalars().all() 
    
    status_list = []

    for budget in budgets:
        expense_query = select(func.sum(models.Expense.amount)).where(
            models.Expense.category_id == budget.category_id,
            models.Expense.user_id == current_user.id,
        )
        expense_result = await db.execute(expense_query)
        total_spent = expense_result.scalar() or 0

        # DÜZELTME 2: budget.limit -> budget.amount_limit
        remaining = budget.amount_limit - total_spent
        
        # DÜZELTME 3: budget.limit -> budget.amount_limit
        usage_percent = (total_spent / budget.amount_limit) * 100 if budget.amount_limit > 0 else 0

        status_list.append({
            "category_name": f"Kategori ID: {budget.category_id}",
            "limit": budget.amount_limit, # Şemada 'limit' istiyor, modelden 'amount_limit' veriyoruz.
            "spent": total_spent,
            "remaining": remaining,
            "usage_percent": round(usage_percent, 1)
        })
        
    return status_list