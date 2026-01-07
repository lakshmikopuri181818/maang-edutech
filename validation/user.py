from typing import Optional
from pydantic import BaseModel,EmailStr

class user_create_request(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str = "STUDENT"
    profile_pic: Optional[str] = None
    college: Optional[str] = None
    branch: Optional[str] = None
    graduation_year: Optional[int] = None
    city: Optional[str] = None

class user_login(BaseModel):
    email:EmailStr
    password:str
    
class user_response(BaseModel):
    name:str
    email:EmailStr
    role:str
    
