from typing import Optional
from sqlmodel import Field, SQLModel

# ------------------- Base User -------------------
class UserBase(SQLModel):
    email: str = Field(unique=True, index=True)
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    full_name: Optional[str] = None

# ------------------- Main User Table -------------------
class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    firebase_uid: Optional[str] = Field(default=None, sa_column_kwargs={"nullable": True})
    role: str = Field(default="Parent")  # Parent or Child
    parent_id: Optional[int] = Field(default=None, sa_column_kwargs={"nullable": True})

# ------------------- Schemas -------------------
class UserRead(UserBase):
    id: int
    firebase_uid: Optional[str]
    role: str
    parent_id: Optional[int]

class UserCreate(UserBase):
    role: Optional[str] = "Parent"
    parent_id: Optional[int] = None
