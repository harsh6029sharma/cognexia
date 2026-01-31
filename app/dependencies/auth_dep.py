from fastapi.security import OAuth2PasswordBearer
from app.db.database import sessionDep
from fastapi import Depends,HTTPException
from app.utils.auth_utils import decode_token
from sqlalchemy import select
from app.models.auth_models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

async def get_current_user(session:sessionDep, token = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # if payload exist 
    stmt = select(User).where(User.id == int(payload.get("sub")))
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404,detail="User not found")
    # if user exist in database
    return user


# To check if the user is admin or not 
async def require_admin(user:User = Depends(get_current_user)):
    if not user.role == "admin":
        raise HTTPException(status_code=403, detail="user is not an admin ")
    # if user is admin 
    return user