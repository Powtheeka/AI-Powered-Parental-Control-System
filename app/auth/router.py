# router.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.database.models import User
from app.database.db import get_async_session
from app.auth.service import send_parent_otp, create_child_account
from app.auth.dependencies import get_current_active_user
from app.auth.jwt import create_access_token

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

# -------------------------- In-memory OTP store --------------------------
otp_store = {}

# -------------------------- Request Models --------------------------
class OTPRequest(BaseModel):
    email: EmailStr

class VerifyOTPRequest(BaseModel):
    email: EmailStr
    otp: str

class ChildAccountRequest(BaseModel):
    email: EmailStr
    password: str | None = None  # optional if not used


# ============================================================ 1️⃣ SEND OTP
@router.post("/send-otp/", summary="Send OTP to parent email")
async def send_otp(
    request: OTPRequest,
    session: AsyncSession = Depends(get_async_session)
):
    """
    Sends OTP to parent's email. Creates parent user in DB if not exists.
    """
    otp = await send_parent_otp(request.email, session)
    otp_store[request.email] = otp
    return {"message": f"OTP sent to {request.email}"}


# ============================================================ 2️⃣ VERIFY OTP + RETURN JWT
@router.post("/verify-otp/", summary="Verify OTP and return JWT token")
async def verify_otp(
    request: VerifyOTPRequest,
    session: AsyncSession = Depends(get_async_session)
):
    # Check OTP in memory
    if request.email not in otp_store or otp_store[request.email] != request.otp:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    # Remove OTP after verification
    del otp_store[request.email]

    # Fetch or create parent user in DB
    statement = select(User).where(User.email == request.email)
    result = await session.exec(statement)
    user = result.first()

    if not user:
        user = User(email=request.email, role="Parent", is_active=True)
        session.add(user)
        await session.commit()
        await session.refresh(user)

    # Generate JWT token
    access_token = create_access_token(data={"sub": str(user.id)})

    return {
        "message": "OTP verified successfully",
        "parent_id": user.id,
        "email": user.email,
        "access_token": access_token,
        "token_type": "bearer"
    }


# ============================================================ 3️⃣ CREATE CHILD ACCOUNT
@router.post("/create-child/", summary="Create a child account (authorized parent only)")
async def create_child(
    request: ChildAccountRequest,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Creates a child account linked to an authorized parent.
    Requires JWT authentication of the parent.
    """
    child = await create_child_account(
        parent_id=current_user.id,   # match parameter name in service.py
        child_email=request.email,    # or child_email if you rename in service.py
        session=session
    )
    return {"message": "Child account created successfully", "child": child}
