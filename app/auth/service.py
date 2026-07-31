# service.py
from fastapi import HTTPException, status
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.models import User
from app.auth.email_otp import send_email_otp

async def send_parent_otp(email: str, session: AsyncSession) -> str:
    """
    Sends OTP to parent's email and ensures parent exists in DB.
    """
    try:
        statement = select(User).where(User.email == email)
        result = await session.exec(statement)
        user = result.first()

        if not user:
            user = User(
                email=email,
                role="Parent",
                is_active=True
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)

        otp = send_email_otp(email)
        return otp
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to send OTP: {e}"
        )

async def create_child_account(parent_id: int, child_email: str, session: AsyncSession) -> User:
    """
    Creates or retrieves a child account linked to a parent.
    """

    try:
        # Check parent
        statement = select(User).where(User.id == parent_id)
        result = await session.exec(statement)
        parent_user = result.first()

        if not parent_user or parent_user.role != "Parent":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only parents can access child accounts."
            )

        # Check if child already exists
        statement = select(User).where(
            (User.email == child_email) & (User.role == "Child")
        )
        result = await session.exec(statement)
        existing_child = result.first()

        # If child exists → return it
        if existing_child:
            return existing_child

        # Otherwise create new child
        child_user = User(
            email=child_email,
            role="Child",
            is_active=True,
            parent_id=parent_user.id
        )

        session.add(child_user)
        await session.commit()
        await session.refresh(child_user)

        return child_user

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to access/create child account: {e}"
        )