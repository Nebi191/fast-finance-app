from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import models, schemas, auth_utils
from database import get_db
from typing import List


router = APIRouter(prefix="/incomes", tags=["Incomes"])

class IncomeUpdate(BaseModel):
    title: str | None = None
    amount: Decimal | None = None


@router.post("/", response_model=schemas.IncomeResponse, status_code=status.HTTP_201_CREATED)
async def create_income(
    income: schemas.IncomeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    
    if income.account_id:
        query = select(models.Account).where(
            models.Account.id == income.account_id,
            models.Account.user_id == current_user.id
        )
        result = await db.execute(query)
        account = result.scalar_one_or_none()

        if account:
            
            account.balance += income.amount
            db.add(account)
        else:
             raise HTTPException(status_code=404, detail="Seçilen hesap bulunamadı.")


    new_income = models.Income(**income.model_dump(), user_id=current_user.id)
    db.add(new_income)
    await db.commit()
    await db.refresh(new_income)
    return new_income



@router.get("/", response_model=List[schemas.IncomeResponse])
async def get_incomes(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    query = select(models.Income).where(models.Income.user_id == current_user.id)
    result = await db.execute(query)
    return result.scalars().all()



@router.put("/{income_id}", response_model=schemas.IncomeResponse)
async def update_income(
    income_id: int,
    income_update: IncomeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    
    query = select(models.Income).where(
        models.Income.id == income_id, 
        models.Income.user_id == current_user.id
    )
    result = await db.execute(query)
    db_income = result.scalar_one_or_none()

    if not db_income:
        raise HTTPException(status_code=404, detail="Gelir bulunamadı.")

    
    if income_update.amount is not None and db_income.account_id:
        
        
        amount_diff = income_update.amount - db_income.amount
        
        
        q_account = select(models.Account).where(models.Account.id == db_income.account_id)
        res_account = await db.execute(q_account)
        account = res_account.scalar_one_or_none()
        
        if account:
            
            account.balance += amount_diff 
            db.add(account)

    
    if income_update.title is not None:
        db_income.title = income_update.title
    if income_update.amount is not None:
        db_income.amount = income_update.amount

    db.add(db_income)
    await db.commit()
    await db.refresh(db_income)
    
    return db_income
