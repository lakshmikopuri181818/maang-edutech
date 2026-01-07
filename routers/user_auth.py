from datetime import datetime, timedelta
import os
import random
import string
from typing import Annotated, Optional
import uuid
from fastapi import APIRouter, Depends, File,HTTPException, Query, UploadFile,status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from requests import Session
from utilities.database import get_db
from models.user import user
from passlib.context import CryptContext
from validation.user import user_create_request,user_response,user_login
from utils import create_jwt_token, get_password_hash,verifypassword
from utils import get_authentication,verify_jwt_token

router=APIRouter(tags=["auth"])

db_dependency = Annotated[Session, Depends(get_db)]



@router.post("/auth", response_model=user_response)
async def register(db:db_dependency,user_data:user_create_request):
    exist_user = db.query(user).filter(user.email == user_data.email).first()
    if exist_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_pwd = get_password_hash(user_data.password)

    new_user = user(
        name=user_data.name,
        email=user_data.email,
        password=hashed_pwd,
        role=user_data.role,
        profile_pic=user_data.profile_pic,
        college=user_data.college,
        branch=user_data.branch,
        graduation_year=user_data.graduation_year,
        city=user_data.city,
        is_active=True
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/auth/login-user")
async def login_user(db:db_dependency,form_data: OAuth2PasswordRequestForm = Depends()):
    print("1-----")
    user_model=get_authentication(db,form_data.username,form_data.password)
    print("2---------")
    # validate user
    user_model.last_login_at = datetime.utcnow()
    db.commit()
    token = create_jwt_token(user_model.name)
    print("3-----")

    return {
        "access_token": token["access_token"],
        "token_type": "bearer"
    }




oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login-user")

def get_current_user(
    db: db_dependency,
    token: str = Depends(oauth2_scheme)
):
    print("TOKEN RECEIVED:", token) 
    user_name = verify_jwt_token(token)
    if not user_name:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    user_obj = db.query(user).filter(user.name == user_name).first()
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user_obj


@router.get("/me")
def current_user(current_user: user = Depends(get_current_user)):
      return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role,
        "profile_pic": current_user.profile_pic,
        "college": current_user.college,
        "branch": current_user.branch,
        "graduation_year": current_user.graduation_year,
        "city": current_user.city,
        "is_active": current_user.is_active,
        "last_login_at": current_user.last_login_at
    }

@router.put("/user/profile-update")
async def update_profile(db:db_dependency,name:str,current_user=Depends(get_current_user)):
    current_user.name=name
    db.commit()
    return {"message": "Profile name updated successfully"}

@router.put("/user/upload-profile")
async def upload_profile(db:db_dependency,file:UploadFile=File(...),current_user=Depends(get_current_user)):
    ext=file.filename.split(".")[-1]
    filename = f"user_{current_user.id}_{uuid.uuid4()}.{ext}"
    upload_dir = "media/profile_pics"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, filename)
    db_user=db.query(user).filter(user.id==current_user.id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    current_user.profile_pic = file_path
    db.commit()
    db.refresh(db_user)
    return {"profile_pic": file_path}

@router.put("/user/update-profile-details")
async def update_profile_details(
    db:db_dependency,
    collage:Optional[str],
    branch:Optional[str],
    graduation_year: Optional[int],
    city: Optional[str],
    current_user: user = Depends(get_current_user)):
    if collage:
        current_user.college=collage
    if branch:
        current_user.branch = branch
    if graduation_year:
        current_user.graduation_year = graduation_year
    if city:
        current_user.city = city
        db.commit()
    return {"message": "Profile details updated successfully"}

@router.put("/user/forgot-password")
async def forgot_password(db:db_dependency,email:str):
    user_model=db.query(user).filter(user.email==email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    otp="".join(random.choices(string.digits,k=4))
    user_model.otp=otp
    user_model.otp_expires=datetime.utcnow() + timedelta(minutes=10)
    db.commit()
    subject = "Password Reset OTP"
    body = f"Your OTP is {otp}. Valid for 10 minutes."
    # await send_notification(email, subject, body)
    return {
    "message": f"{otp} sent to registered email"
}

@router.put("/user/verify-otp")
async def verify_otp(db:db_dependency,email:str,otp:str):
    user_model=db.query(user).filter(user.email==email).first()
    if not user_model:
        raise HTTPException(status_code=404, detail="User not found")
    if user_model.otp!=otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")
    if user_model.otp_expires<=datetime.utcnow():
        raise HTTPException(status_code=400, detail="OTP expired")
    return {"message": "OTP verified successfully"}

@router.put("/user/chanage-password")
async def change_password(db:db_dependency,old_password:str,new_password:str,current_user:user=Depends(get_current_user)):
    if not verifypassword(old_password,current_user.password):
        raise HTTPException(status_code=401, detail="Old password incorrect")
    current_user.password=get_password_hash(new_password)
    db.commit()
    return {"message": "Password changed successfully"}

@router.put("/user/reset-password")
async def reset_password(db:db_dependency,email:str,new_password:str): 
    user_found=db.query(user).filter(user.email==email).first()
    if not user_found:
        raise HTTPException(status_code=404, detail="User not found")
    user_found.password=get_password_hash(new_password)
    db.commit()
    return {"message": "Password reset successful"}
