from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
import firebase_admin
from firebase_admin import auth

router = APIRouter()

class ChildCreate(BaseModel):
    email: EmailStr
    password: str
    display_name: str | None = None

@router.post("/create-child/")
async def create_child(child: ChildCreate):
    try:
        user = auth.create_user(
            email=child.email,
            password=child.password,
            display_name=child.display_name
        )
        return {
            "message": "Child account created successfully",
            "uid": user.uid,
            "email": user.email,
            "display_name": user.display_name
        }
    except auth.EmailAlreadyExistsError:
        raise HTTPException(status_code=400, detail="Email already exists")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
