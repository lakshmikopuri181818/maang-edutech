from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime
)
from sqlalchemy.sql import func
from utilities.database import Base

class user(Base):
    __tablename__ = "users"

    # Identity
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String(20), default="STUDENT")

    # Profile
    profile_pic = Column(String, nullable=True)
    phone = Column(String(15), nullable=True)
    college = Column(String(150), nullable=True)
    graduation_year = Column(Integer, nullable=True)
    degree = Column(String(50), nullable=True)
    branch = Column(String(50), nullable=True)
    city = Column(String(50), nullable=True)

    # Platform flags
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)

    # Learning state
    current_course_id = Column(Integer, nullable=True)
    current_session_id = Column(Integer, nullable=True)
    onboarding_completed = Column(Boolean, default=False)

    # Audit
    last_login_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    otp = Column(String, nullable=True)
    otp_expires = Column(DateTime, nullable=True)
