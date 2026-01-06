from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import models, schemas, auth_utils
from database import get_db
from typing import List

router = APIRouter(prefix="/logs", tags=["Activity Logs"])

@router.get("/", response_model=List[schemas.LogResponse])
async def get_my_logs(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    query = select(models.AuditLog).where(models.AuditLog.user_id == current_user.id).order_by(models.AuditLog.timestamp)
    result = await db.execute(query)
    return result.scalars().all()