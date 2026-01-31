from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.auth_schema import UserCreate,UserOut
from app.models.auth_models import User,RefreshToken
from sqlalchemy import select
from fastapi import HTTPException,status
from app.utils.auth_utils import get_password_hash,create_access_token,create_refresh_token,verify_password
from datetime import datetime, timezone,timedelta
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends
from decouple import config

SECRET_KEY = config("SECRET_KEY")
ALGORITHM = config("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = config("ACCESS_TOKEN_EXPIRE_MINUTES", cast=int)
REFRESH_TOKEN_EXPIRE_DAYS = config("REFRESH_TOKEN_EXPIRE_DAYS", default=7, cast=int)

async def signup(session:AsyncSession, user_in:UserCreate):
    # check if the user email exist or not in db 
    stmt = select(User).where(User.email == user_in.email)
    result = await session.execute(stmt)
    exist_user = result.scalars().first()
    if exist_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User email already exist.")
    
    # creating new user if not exist
    hashed_password = get_password_hash(user_in.password)
    new_user = User(
        name=user_in.name,
        email=user_in.email,
        hashed_password = hashed_password,
        role=user_in.role
    )
    try:
        session.add(new_user)
        # keys generate karta hai without even commit
        await session.flush()
        # creating access token 
        token_data={"sub":str(new_user.id)}
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        # saving refresh token in Refesh Token table
        db_refresh_token = RefreshToken(
            user_id=new_user.id,
            token=refresh_token,
            expires_at=datetime.now(timezone.utc)+timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        )
        session.add(db_refresh_token)
        await session.commit()

        return {
            "access_token":access_token,
            "refresh_token":refresh_token,
            "token_type":"bearer",
            "user":new_user
        }
    except Exception as e:
        await session.rollback()
        # logging error
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: Could not register user.error is : {str(e)}"
        )
    
async def authenticate_user(session:AsyncSession, email:str, password:str):
    # find the user in db
    # here treat email as email
    stmt = select(User).where(User.email == email)
    result = await session.execute(stmt)
    user = result.scalars().first()
    # raise error if user not exist
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate":"Bearer"}
        )
    # if user account is not active then block him
    if not user.is_active:
        raise HTTPException(status_code=400, detail="User account is disabled")
    
    return user