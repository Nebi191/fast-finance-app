from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import models, schemas, auth_utils
from database import get_db
from typing import List
from activity_logger import log_activity

router = APIRouter(prefix="/transfers", tags=["Transfers (Virman)"])

@router.post("/", response_model=schemas.TransferResponse)
async def create_transfer(
    transfer: schemas.TransferCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    
    if transfer.from_account_id == transfer.to_account_id:
        raise HTTPException(status_code=400, detail="Aynı hesaba transfer yapamazsınız.")

    
    q_from = select(models.Account).where(models.Account.id == transfer.from_account_id, models.Account.user_id == current_user.id)
    res_from = await db.execute(q_from)
    acc_from = res_from.scalar_one_or_none()

    q_to = select(models.Account).where(models.Account.id == transfer.to_account_id, models.Account.user_id == current_user.id)
    res_to = await db.execute(q_to)
    acc_to = res_to.scalar_one_or_none()

    if not acc_from or not acc_to:
        raise HTTPException(status_code=404, detail="One of the accounts could not be found.")
    
    if acc_from.balance < transfer.amount:
        raise HTTPException(status_code=400, detail="insufficient balance")
    
    acc_from.balance -= transfer.amount
    acc_to.balance += transfer.amount

    new_transfer = models.Transfer(
        **transfer.model_dump(),
        user_id=current_user.id
    )
    db.add(new_transfer)
    db.add(acc_from)
    db.add(acc_to)
    #--- LOGS ---
    await log_activity(
        db=db,
        user_id=current_user.id,
        action="TRANSFER",
        details=f"{acc_from.name} -> {acc_to.name}: {transfer.amount} TL ({transfer.description})"
    )





    await db.commit()
    await db.refresh(new_transfer)

    return new_transfer