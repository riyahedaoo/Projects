"""
Authentication endpoints - Phone + OTP flow
"""
from datetime import datetime, timedelta
from typing import Optional
import random

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.db.database import get_db
from api.db.models import User

router = APIRouter()

# Simple in-memory OTP store (in production, use Redis)
OTPs = {}

class SendOTPRequest(BaseModel):
    phone: str

class VerifyOTPRequest(BaseModel):
    phone: str
    otp: str
    name: Optional[str] = None  # Required for new users

class OTPResponse(BaseModel):
    success: bool
    message: str
    user_id: Optional[int] = None
    is_new_user: bool = False


@router.post("/send-otp", response_model=OTPResponse)
async def send_otp(request: SendOTPRequest, db: Session = Depends(get_db)):
    """Send OTP to phone number (mock - just logs it)"""
    phone = request.phone
    
    # Check if user exists
    result = db.execute(select(User).where(User.phone == phone))
    user = result.scalar_one_or_none()
    
    # Generate 6-digit OTP (constant for development)
    otp = "123456"
    
    # Store OTP (expires in 5 minutes)
    OTPs[phone] = {"otp": otp, "expires_at": datetime.now() + timedelta(minutes=5)}
    
    # In production, send SMS via Twilio/other service
    # For now, log it (you can see it in server logs)
    print(f"OTP for {phone}: {otp}")
    
    return OTPResponse(
        success=True,
        message=f"OTP sent to {phone}",
        is_new_user=(user is None)
    )


@router.post("/verify-otp", response_model=OTPResponse)
async def verify_otp(request: VerifyOTPRequest, db: Session = Depends(get_db)):
    """Verify OTP and create/get user"""
    phone = request.phone
    otp = request.otp
    name = request.name
    
    # Check OTP
    if phone not in OTPs:
        raise HTTPException(status_code=400, detail="No OTP sent for this phone")
    
    stored_otp = OTPs[phone]
    
    # Check expiration
    if datetime.now() > stored_otp["expires_at"]:
        del OTPs[phone]
        raise HTTPException(status_code=400, detail="OTP expired")
    
    # Verify OTP
    if stored_otp["otp"] != otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")
    
    # Clear OTP after successful verification
    del OTPs[phone]
    
    # Check if user exists
    result = db.execute(select(User).where(User.phone == phone))
    user = result.scalar_one_or_none()
    
    if user is None:
        # Create new user
        if not name:
            raise HTTPException(status_code=400, detail="Name required for new users")
        
        user = User(
            name=name,
            phone=phone,
            created_at=datetime.now()
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        return OTPResponse(
            success=True,
            message="User created successfully",
            user_id=user.id,
            is_new_user=True
        )
    else:
        # Existing user
        return OTPResponse(
            success=True,
            message="Login successful",
            user_id=user.id,
            is_new_user=False
        )
