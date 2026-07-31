from pydantic import BaseModel
from typing import Optional, Dict, List


class MessageIn(BaseModel):
    parent_id: int
    child_id: Optional[int]
    content: str


class ScoreOut(BaseModel):
    scores: Dict[str, float]
    predicted: List[str]


class FlaggedMessageOut(BaseModel):
    id: int
    parent_id: int
    child_id: Optional[int]
    message: str
    labels: List[str]
    scores: Dict[str, float]
    metadata: Optional[str]
    notified: bool
    created_at: str
