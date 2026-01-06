from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import models, schemas, auth_utils
from database import get_db

router = APIRouter(
    prefix="/categories",
    tags=["categories"]
)


@router.post("/", response_model=schemas.CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category: schemas.CategoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    query = select(models.Category).where(
        models.Category.name == category.name,
        models.Category.user_id == current_user.id
    )
    result = await db.execute(query)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="This category already exists.")
    
    new_category = models.Category(
        name=category.name,
        user_id=current_user.id
    )
    db.add(new_category)
    await db.commit()
    await db.refresh(new_category)
    return new_category

@router.get("/", response_model=list[schemas.CategoryResponse])
async def get_categories(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(auth_utils.get_current_user)
):
    query = select(models.Category).where(models.Category.user_id == current_user.id)
    result = await db.execute(query)
    return result.scalars().all()