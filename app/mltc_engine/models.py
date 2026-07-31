from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime


class FlaggedMessage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    parent_id: int
    child_id: Optional[int] = Field(default=None, sa_column_kwargs={"nullable": True})
    message: str

    # Renamed from "metadata" → "extra_info" (safe name)
    extra_info: Optional[str] = Field(default=None, sa_column_kwargs={"nullable": True})

    labels_json: Optional[str] = Field(default=None, sa_column_kwargs={"nullable": True})
    scores_json: Optional[str] = Field(default=None, sa_column_kwargs={"nullable": True})

    notified: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
