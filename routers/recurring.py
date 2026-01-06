from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from dateutil.relativedelta import relativedelta 
import models, schemas, auth_utils
from database import get_db
from typing import List 
from datetime import datetime

router = APIRouter(prefix="/recurring", tags=["Recurring Expenses"])


@router.post("/", response_model=schemas.RecurringExpenseResponse)
async def create_recurring(
    recurring: schemas.RecurringExpenseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    new_recurring = models.RecurringExpense(
        **recurring.model_dump(),
        next_due_date=recurring.start_date,
        user_id=current_user.id
    )
    db.add(new_recurring)
    await db.commit()
    await db.refresh(new_recurring)
    return new_recurring


@router.get("/", response_model=list[schemas.RecurringExpenseResponse])
async def get_recurring(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    
    query = select(models.RecurringExpense).where(models.RecurringExpense.user_id == current_user.id)
    result = await db.execute(query)
    
    
    return result.scalars().all()


@router.post("/process-due", status_code=200)
async def process_due_payments(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    now = datetime.now()

    query = select(models.RecurringExpense).where(
        models.RecurringExpense.user_id == current_user.id,
        models.RecurringExpense.is_active == True,
        models.RecurringExpense.next_due_date <= now
    )
    result = await db.execute(query)
    due_items = result.scalars().all()
    
    processed_count = 0
    messages = []

    for item in due_items:
        account_query = select(models.Account).where(models.Account.id == item.account_id)
        acc_result = await db.execute(account_query)
        account = acc_result.scalar_one_or_none()

        if not account:
            messages.append(f"{item.title} No account found, skipped.")
            continue

        if account.balance < item.amount:
            messages.append(f"{item.title} insufficent balance! ({account.balance} < {item.amount})")
            continue

        account.balance -= item.amount

        
        new_expense = models.Expense(
            title=f"{item.title} (Automatic)",
            amount=item.amount, 
            category_id=item.category_id,
            account_id=item.account_id,
            user_id=current_user.id,
            date=now
        )
        db.add(new_expense)

        if item.period == models.RecurringPeriod.MONTHLY:
            item.next_due_date += relativedelta(months=1)
        elif item.period == models.RecurringPeriod.WEEKLY:
            item.next_due_date += relativedelta(weeks=1)
        elif item.period == models.RecurringPeriod.YEARLY:
            item.next_due_date += relativedelta(years=1)

        processed_count += 1
        db.add(item)
        db.add(account)

    await db.commit() 

    return {
        "message": f"{processed_count} automated payments were processed successfully.",
        "details": messages
    }