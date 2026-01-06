import os
from argon2 import PasswordHasher
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timedelta, timezone
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy import select
import models, database
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db

current_dir = Path(__file__).parent
load_dotenv(dotenv_path=current_dir / ".env")

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24
PEPPER = os.getenv("SECRET_PEPPER", "default_pepper_if_missing")

if not SECRET_KEY:
    raise ValueError("HATA: JWT_SECRET_KEY yüklenemedi!")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")
ph = PasswordHasher()

def get_password_hash(password: str) -> str:
    peppered_password = password + PEPPER
    return ph.hash(peppered_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        peppered_password = plain_password + PEPPER
        return ph.verify(hashed_password, peppered_password)
    except Exception:
        return False

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire}) 
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(
    token: str = Depends(oauth2_scheme), 
    db: AsyncSession = Depends(get_db) 
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    
    query = select(models.TokenBlockList).where(models.TokenBlockList.token == token)
    result = await db.execute(query)
    
    if result.scalar_one_or_none(): 
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="This session has ended. Please log in again."
        )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        
        user_id: str = payload.get("sub") 
        
        if user_id is None:
            raise credentials_exception
            
    except JWTError:
        raise credentials_exception
    
    
    query = select(models.User).where(models.User.id == int(user_id))
    result = await db.execute(query)
    user = result.scalar_one_or_none() 

    if user is None:
        raise credentials_exception
        
    return user