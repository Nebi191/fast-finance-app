from sqlalchemy.ext.asyncio import AsyncSession
import models


async def log_activity(db: AsyncSession, user_id: int, action: str, details: str):
    
    new_log = models.AuditLog(
        user_id = user_id,
        action=action,
        details=details
    )
    db.add(new_log)
