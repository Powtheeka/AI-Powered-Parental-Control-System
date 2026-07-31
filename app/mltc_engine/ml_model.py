from pathlib import Path
import logging

BASE = Path(__file__).parent

try:
    import joblib
    _VEC = joblib.load(BASE / "tfidf.joblib")
    _CLF = joblib.load(BASE / "clf.joblib")
    _MLB = joblib.load(BASE / "labels.joblib")
    _HAS_MODEL = True
    logging.info("MLTC models loaded: tfidf, clf, labels")
except Exception as e:
    _VEC = None
    _CLF = None
    _MLB = None
    _HAS_MODEL = False
    logging.warning("MLTC model files not found or failed to load: %s", e)


def predict(text: str, threshold: float = 0.5) -> dict:
    """
    Returns:
      - scores: {label: probability}
      - predicted: [labels above threshold]
    """
    text = (text or "").strip()
    if not text:
        return {"scores": {}, "predicted": []}

    if _HAS_MODEL and _VEC is not None and _CLF is not None and _MLB is not None:
        vec = _VEC.transform([text])
        try:
            probs = _CLF.predict_proba(vec)[0]
        except Exception:
            # fallback: if predict_proba not available, try decision_function scaled to 0..1
            try:
                from sklearn.preprocessing import MinMaxScaler
                decisions = _CLF.decision_function(vec)[0]
                scaler = MinMaxScaler()
                probs = scaler.fit_transform(decisions.reshape(-1, 1)).ravel()
            except Exception:
                probs = [0.0] * len(_MLB.classes_)

        labels = list(_MLB.classes_)
        scores = {labels[i]: float(probs[i]) for i in range(len(labels))}
        predicted = [labels[i] for i in range(len(labels)) if probs[i] >= threshold]
        return {"scores": scores, "predicted": predicted}

    # Fallback heuristic if model missing
    lowered = text.lower()
    keywords_map = {
        "self_harm": ["kill myself", "i want to die", "end it all", "suicide", "i will die"],
        "cyberbullying": ["you are stupid", "hate you", "idiot", "moron", "stupid"],
        "sexual": ["nude", "nudes", "send pics", "sex", "sexually"],
        "violence": ["kill", "stab", "fight", "beat you"],
        "profanity": ["fuck", "shit", "bitch"]
    }
    scores = {}
    for label, kwlist in keywords_map.items():
        matches = sum(1 for k in kwlist if k in lowered)
        scores[label] = min(1.0, matches / max(1, len(kwlist)))
    predicted = [l for l, s in scores.items() if s >= threshold]
    return {"scores": scores, "predicted": predicted}
