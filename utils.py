from logging import Logger
import logging
from typing import Annotated
from fastapi import HTTPException,status
from fastapi.security import OAuth2PasswordBearer
import jwt
from models.user import user
from utilities.database import get_db
from passlib.context import CryptContext
from datetime import datetime, timedelta
from utilities.constants import JWT_EXPIRY_WINDOW_IN_HOURS,JWT_SECRET_KEY,JWT_ENCODING_ALGORITHM
import utilities.logger as Logger



bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


error_logger = Logger.get_logger('error', logging.ERROR)
info_logger = Logger.get_logger('info', logging.INFO)

def get_authentication(db,username,password):

    user_obj=db.query(user).filter(user.name==username).first()
    if not user_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="user not found")
    
    if not verifypassword(password,user_obj.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="invalid password")
    print("printing userobj---------",user_obj)
    return user_obj


def verifypassword(plain_password,hashedpassword):
   return  bcrypt_context.verify(plain_password,hashedpassword)
    
def get_password_hash(password):
   return  bcrypt_context.hash(password)


def create_jwt_token(name: str):
    try:
        expiration_time = datetime.utcnow() + timedelta(hours=JWT_EXPIRY_WINDOW_IN_HOURS)
        payload = {
            "user_name": name,
            "exp": expiration_time
        }
        token = jwt.encode(
            payload,
            key=JWT_SECRET_KEY,
            algorithm=JWT_ENCODING_ALGORITHM
        )
        info_logger.info("create token sucessfully")
        return {
        "access_token": token
    }
    except Exception:
        error_logger.exception("JWT creation failed")
        return None

def verify_jwt_token(auth_token: str):
    try:
        payload = jwt.decode(
            auth_token,
            key=JWT_SECRET_KEY,
            algorithms=[JWT_ENCODING_ALGORITHM]
        )
        print("JWT PAYLOAD:", payload)
        return payload.get("user_name")
    except jwt.ExpiredSignatureError:
        return None
    except jwt.PyJWTError:
        return None

