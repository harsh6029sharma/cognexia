from fastapi import APIRouter,Depends
from app.db.database import sessionDep
from app.schemas.auth_schema import UserCreate,UserOut
from app.services.auth_services import signup,authenticate_user
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import HTTPException,status
from fastapi.responses import JSONResponse
from app.utils.auth_utils import create_tokens
from app.dependencies.auth_dep import get_current_user
from fastapi.requests import Request
from app.utils.auth_utils import verify_refresh_token
from fastapi.background import BackgroundTasks
from app.utils.redis_client import get_redis
import redis.asyncio as redis
from app.utils.generate_otp import generate_otp
from app.utils.send_otp_email import send_otp_email
from app.schemas.auth_schema import ResetPasswordSchema,ChangePasswordSchema
from app.services.auth_services import get_password_hash
from app.models.auth_models import User,RefreshToken
from sqlalchemy import select,update
from app.utils.auth_utils import verify_password
from fastapi.requests import Request
from fastapi.responses import Response

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/signup",response_model=UserOut)
async def SignUp(session:sessionDep,user_in:UserCreate):
    return await signup(session,user_in)

@router.post("/login")
async def Login(session:sessionDep, form_data:OAuth2PasswordRequestForm=Depends()):
    user = await authenticate_user(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    tokens = await create_tokens(session,user)
    # access token return in responses
    response = JSONResponse(content={"access_token":tokens["access_token"]})
    # now save the refresh token in cookies
    response.set_cookie("refresh_token", tokens["refresh_token"], httponly=True, secure=True, samesite="lax", max_age=60*60*24*7)
    return response


@router.get("/me",response_model=UserOut)
def current_user(user = Depends(get_current_user)):
    return user


@router.post("/refresh")
async def refresh_token(session:sessionDep, request:Request):
    token = request.cookies.get("refresh_token")
    # if cookie does not exist-> which means user is not loggedin
    if not token:
        raise HTTPException(status_code=401, detail="Missing refresh token")
    
    user = await verify_refresh_token(session,token)
    if not user:
        raise HTTPException(status_code=401,detail="Invalid or expired refresh token")
    # if everything is okay then create access token and refresh token
    return await create_tokens(session,user)


@router.post("/forgot-password")
async def forgot_password(email:str, background_tasks:BackgroundTasks, db:redis.Redis = Depends(get_redis)):
    otp = generate_otp()
    # save to redis
    await db.set(f"otp:{email}", otp, ex=300)  #valid for 5 minutes
    # use backgroundtask to register
    background_tasks.add_task(send_otp_email, email, otp)
    return {"message": "If this email is registered, an OTP has been sent."}


@router.post("/verify-otp")
async def verify_otp(email:str,user_otp:str, db:redis.Redis = Depends(get_redis)):
    # fetched stored otp in redis
    stored_otp = await db.get(f"otp:{email}")

    if not stored_otp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP expired or never requested."
        )
    
    # if stored otp does not match with userotp
    if stored_otp != user_otp:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid OTP."
        )
    
    await db.delete(f"otp:{email}")

    await db.set(f"verified_reset:{email}", "true", ex=300)

    return {
        "status": "success",
        "message": "OTP verified. You can now reset your password."
    }


@router.post("/reset-password")
async def reset_password(session:sessionDep, data:ResetPasswordSchema,db:redis.Redis = Depends(get_redis)):

    # first check if it is verified by otp or not
    is_verified = await db.get(f"verified_reset:{data.email}")
    if not is_verified:
        raise HTTPException(status_code=403, detail="OTP verification required before reset.")
    
    if data.new_password != data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    
    if len(data.new_password) < 8:
        raise HTTPException(status_code=400, detail="Password too short")

    new_hashed_password = get_password_hash(data.new_password)

    # saving in database
    stmt = select(User).where(User.email==data.email)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    user.hashed_password = new_hashed_password
    session.add(user)
    await session.commit()
    await db.delete(f"verified_reset:{data.email}")
    return {"message": "Password has been reset successfully. Please login with your new password."}


# user should be logged in to change the password
@router.post("/change-password")
async def change_password(session:sessionDep, data:ChangePasswordSchema, current_user:User=Depends(get_current_user)):
    if data.new_password != data.confirm_password:
        raise HTTPException(status_code=400, detail="New passwords do not match")
   
    # check if the old password is same is as stored in db
    is_valid = verify_password(data.old_password, current_user.hashed_password)

    if not is_valid:
        raise HTTPException(status_code=400, detail="Incorrect current password")
    
    # if valid then we update the old password with new one
    current_user.hashed_password = get_password_hash(data.new_password)
    session.add(current_user)
    await session.commit()
    await session.refresh(current_user)
    return {"message": "Password updated successfully"}


@router.post("/logout")
async def logout(request:Request, response:Response, session:sessionDep, current_user:User=Depends(get_current_user)):

    refresh_token = request.cookies.get("refresh_token")

    if refresh_token:
        stmt = update(RefreshToken).where(RefreshToken.token == refresh_token).values(is_revoked=True)
        await session.execute(stmt)
        await session.commit()
    
    # delete the refresh token from Browser
    response.delete_cookie("refresh_token")
    return {"message": "Logged out successfully and session invalidated"}