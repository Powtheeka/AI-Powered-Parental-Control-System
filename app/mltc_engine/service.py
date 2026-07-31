import logging
import json
from typing import Optional
from .ml_model import predict
from .models import FlaggedMessage
from app.database.db import get_async_session
from sqlmodel.ext.asyncio.session import AsyncSession

try:
    from app.firebase_module import send_push_to_parent
except Exception:
    send_push_to_parent = None


async def process_message(parent_id: int, child_id: Optional[int], content: str, threshold: float = 0.6) -> dict:
    """
    Run MLTC model, persist flagged message if any label passes threshold, and notify parent.

    Returns: { 'scores': {label: prob}, 'predicted': [labels], 'saved': bool }
    """

    text = content.lower()

    # rule lists
    selfharm_words = [
    "suicide",
    "kill myself",
    "i wish i died",
    "end my life",
    "i want to die",
    "i should die"
]
    threat_words = ["kill", "murder", "attack", "stab", "shoot"]
    harassment_words = ["stupid", "idiot", "loser"]

    # rule based detection
    if any(word in text for word in selfharm_words):
        scores = {"self-harm": 0.95}
        predicted = ["self-harm"]

    elif any(word in text for word in threat_words):
        scores = {"threat": 0.95}
        predicted = ["threat"]

    elif any(word in text for word in harassment_words):
        scores = {"harassment": 0.85}
        predicted = ["harassment"]

    else:
        # run ML model
        res = predict(content, threshold=threshold)
        scores = res.get("scores", {})
        predicted = res.get("predicted", [])

    saved = False

    # Save flagged messages
    if predicted:
        async for session in get_async_session():
            assert isinstance(session, AsyncSession)

            fm = FlaggedMessage(
                parent_id=parent_id,
                child_id=child_id,
                message=content,
                labels_json=json.dumps(predicted),
                scores_json=json.dumps(scores)
            )

            session.add(fm)
            await session.commit()
            await session.refresh(fm)

            saved = True

            payload = {
                "title": "Risky message detected",
                "body": f"Labels: {', '.join(predicted)}",
                "message_id": fm.id,
                "scores": scores
            }

            if send_push_to_parent:
                try:
                    await send_push_to_parent(parent_id, payload)
                except Exception as e:
                    logging.exception("Failed to send push: %s", e)
            else:
                logging.info("Notification (not sent) to parent %s: %s", parent_id, payload)

    return {
        "scores": scores,
        "predicted": predicted,
        "saved": saved
    }