from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
import models, schemas, auth_utils
from database import get_db
from typing import List

router = APIRouter(
    prefix="/accounts",
    tags=["accounts"]
)

@router.post("/", response_model=schemas.AccountResponse)
async def create_account(account: schemas.AccountCreate, db: AsyncSession = Depends(get_db), current_user = Depends(auth_utils.get_current_user)):
    new_account = models.Account(**account.model_dump(), user_id=current_user.id)
    db.add(new_account)
    await db.commit()
    return new_account

@router.get("/", response_model = List[schemas.AccountResponse])
async def get_accounts(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    query = select(models.Account).where(models.Account.user_id == current_user.id)
    result = await db.execute(query)
    return result.scalars().all()