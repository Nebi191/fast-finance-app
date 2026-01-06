from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from decimal import Decimal 
import models, auth_utils
from database import get_db
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(
    prefix="/expenses",
    tags=["expenses"]
)


class ExpenseCreate(BaseModel):
    title: str

    amount: Decimal 
    account_id: int | None = None
    category_id: int | None = None

class ExpenseResponse(BaseModel):
    id: int
    title: str
    amount: Decimal 
    date: datetime
    
    class Config:
        from_attributes = True

class ExpenseUpdate(BaseModel):
    title: str | None = None
    amount: Decimal | None = None



@router.post("/", response_model=ExpenseResponse)
async def create_expense(
    expense_data: ExpenseCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    new_expense = models.Expense(
        title=expense_data.title,
        amount=expense_data.amount,
        account_id=expense_data.account_id,
        category_id=expense_data.category_id,
        user_id=current_user.id
    )
    
    
    if expense_data.account_id:
        query = select(models.Account).where(
            models.Account.id == expense_data.account_id,
            models.Account.user_id == current_user.id
        )
        result = await db.execute(query)
        account = result.scalar_one_or_none()
        
        
        if account:
            account.balance -= expense_data.amount 
            db.add(account)
    
    db.add(new_expense)
    await db.commit()
    await db.refresh(new_expense)
    return new_expense




@router.get("/")
async def read_expenses(
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    query = select(models.Expense).where(models.Expense.user_id == current_user.id).offset(skip).limit(limit)
    result = await db.execute(query)
    expenses = result.scalars().all()
    return expenses


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(
    expense_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    query = select(models.Expense).where(
        models.Expense.id == expense_id, 
        models.Expense.user_id == current_user.id
    )
    result = await db.execute(query)
    expense = result.scalar_one_or_none()

    if not expense:
        raise HTTPException(status_code=404, detail="Harcama bulunamadı.")

    
    if expense.account_id:
        q_account = select(models.Account).where(models.Account.id == expense.account_id)
        res_account = await db.execute(q_account)
        account = res_account.scalar_one_or_none()
        
        if account:
            account.balance += expense.amount
            db.add(account)

    await db.delete(expense)
    await db.commit()
    
    return None

@router.put("/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: int,
    expense_update: ExpenseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    query = select(models.Expense).where(
        models.Expense.id == expense_id,
        models.Expense.user_id == current_user.id
    )
    result = await db.execute(query)
    db_expense = result.scalar_one_or_none()

    if not db_expense:
        raise HTTPException(status_code=404, detail="Expense not found.")
    
    if expense_update.amount is not None and db_expense.account_id:

        amount_diff = expense_update.amount - db_expense.amount

        q_account = select(models.Account).where(models.Account.id == db_expense.account_id)
        res_account = await db.execute(q_account)
        account = res_account.scalar_one_or_none()

        if account:
            account.balance -= amount_diff
            db.add(account)
    if expense_update.title is not None:
        db_expense.title = expense_update.title
    if expense_update.amount is not None:
        db_expense.amount = expense_update.amount

    db.add(db_expense)
    await db.commit()
    await db.refresh(db_expense)
    return db_expense