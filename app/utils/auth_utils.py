from passlib.context import CryptContext
from jose import jwt,JWTError
from datetime import datetime,timedelta,timezone
from typing import Optional
from decouple import config
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.auth_models import User,RefreshToken
from fastapi import HTTPException
from sqlalchemy import select

SECRET_KEY = config("SECRET_KEY")
ALGORITHM = config("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = config("ACCESS_TOKEN_EXPIRE_MINUTES", cast=int)
REFRESH_TOKEN_EXPIRE_DAYS = config("REFRESH_TOKEN_EXPIRE_DAYS", default=7, cast=int)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# hashing funciton for password(for signup)
def get_password_hash(password:str):
    return pwd_context.hash(password)

# verifying the password function(for login)
def verify_password(plain_password:str, hashed_password:str):
    return pwd_context.verify(plain_password, hashed_password)

# creating access token
def create_access_token(data:dict, expires_delta:Optional[timedelta]=None):
    to_encode = data.copy() #created copy of data
    if expires_delta:
        expire = datetime.now(timezone.utc)+expires_delta
    else:
        expire = datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, ALGORITHM)
    return encoded_jwt  # this will return a encrypted string which is access token

def create_refresh_token(data:dict):
    to_encode=data.copy()
    expire = datetime.now(timezone.utc)+timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp":expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, ALGORITHM)
    return encoded_jwt  # this will return a encrypted string which is access token

def decode_token(token:str):
    try:
        return jwt.decode(token,SECRET_KEY, algorithms=ALGORITHM)
    except JWTError:
        return None

async def create_tokens(session:AsyncSession, user:User):
    # generate tokens
    token_data={"sub":str(user.id)}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    try:
        # save refresh_token in db
        db_refresh_token = RefreshToken(
            user_id=user.id,
            token=refresh_token,
            expires_at=datetime.now(timezone.utc)+timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        )
        session.add(db_refresh_token)
        user.last_login = datetime.now(timezone.utc)
        await session.commit()
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail="Login failed due to server error")


async def verify_refresh_token(session:AsyncSession, token:str):
    # first find out token in db
    stmt = select(RefreshToken).where(RefreshToken.token == token)
    result = await session.scalars(stmt)
    db_token = result.first()

    if db_token and not db_token.is_revoked:
        expires_at = db_token.expires_at
        # check if timezone is aware if not then replace timezone with utc
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at > datetime.now(timezone.utc):
            stmt = select(User).where(User.id == db_token.user_id)
            user = await session.exec(stmt).all()
            return user
    return None