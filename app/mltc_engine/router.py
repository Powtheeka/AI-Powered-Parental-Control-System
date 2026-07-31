from fastapi import APIRouter
from .schemas import MessageIn, ScoreOut
from .service import process_message

router = APIRouter(prefix="/mltc", tags=["mltc"])


@router.post("/score", response_model=ScoreOut)
async def score_message(payload: MessageIn):
    out = await process_message(payload.parent_id, payload.child_id, payload.content)
    return ScoreOut(scores=out.get("scores", {}), predicted=out.get("predicted", []))
