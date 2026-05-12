from datetime import datetime, timezone
from os import getenv
from pathlib import Path
import pickle

import numpy as np
from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import EmailStr

from auth import create_access_token, decode_token, hash_password, verify_password
from db import history_collection, users_collection
from model.feature_utils import extract_lexical_features
from schemas import AuthResponse, HistoryItem, LoginRequest, PredictionResponse, SignupRequest, URLRequest


app = FastAPI(title="Malicious URL Detector API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_DIR = Path(getenv("MODEL_DIR", "model"))


def _load_artifacts() -> None:
    global rf_model, gb_model, feature_names, shap_explainer

    rf_path = MODEL_DIR / "rf_model.pkl"
    gb_path = MODEL_DIR / "gb_model.pkl"
    features_path = MODEL_DIR / "feature_names.pkl"
    explainer_path = MODEL_DIR / "shap_explainer.pkl"

    missing = [p.name for p in [rf_path, gb_path, features_path] if not p.exists()]
    if missing:
        raise RuntimeError(
            "Missing model artifacts. Run `python backend/model/train_model.py` first. Missing: " + ", ".join(missing)
        )

    with open(rf_path, "rb") as rf_file:
        rf_model = pickle.load(rf_file)

    with open(gb_path, "rb") as gb_file:
        gb_model = pickle.load(gb_file)

    with open(features_path, "rb") as feature_file:
        feature_names = pickle.load(feature_file)

    if explainer_path.exists():
        with open(explainer_path, "rb") as explainer_file:
            shap_explainer = pickle.load(explainer_file)
    else:
        shap_explainer = None


@app.on_event("startup")
def startup_event() -> None:
    _load_artifacts()


def _extract_bearer_token(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing authorization token")
    return authorization.split(" ", 1)[1].strip()


def get_current_user_email(authorization: str | None = Header(default=None)) -> EmailStr:
    token = _extract_bearer_token(authorization)
    return decode_token(token)


def _predict_with_explanation(url: str) -> tuple[str, float, list[str]]:
    feature_map = extract_lexical_features(url)
    feature_vector = np.array([[feature_map[name] for name in feature_names]])

    rf_prob = float(rf_model.predict_proba(feature_vector)[0][1])
    gb_prob = float(gb_model.predict_proba(feature_vector)[0][1])

    ensemble_prob = 0.6 * rf_prob + 0.4 * gb_prob
    label = "Malicious" if ensemble_prob > 0.5 else "Safe"
    confidence = float(ensemble_prob if label == "Malicious" else 1.0 - ensemble_prob)

    if shap_explainer is not None:
        shap_values = shap_explainer.shap_values(feature_vector)
        if isinstance(shap_values, list):
            local_values = shap_values[1][0] if len(shap_values) > 1 else shap_values[0][0]
        else:
            local_values = shap_values[0]
    else:
        importances = getattr(rf_model, "feature_importances_", np.zeros(len(feature_names)))
        local_values = importances * feature_vector[0]

    local_values = np.asarray(local_values)
    if local_values.ndim > 1:
        local_values = local_values.reshape(-1)
    try:
        local_values = local_values.astype(float)
    except (TypeError, ValueError):
        local_values = np.asarray(feature_vector[0], dtype=float)

    if local_values.size < len(feature_names):
        padded = np.zeros(len(feature_names), dtype=float)
        padded[: local_values.size] = local_values
        local_values = padded
    elif local_values.size > len(feature_names):
        local_values = local_values[: len(feature_names)]

    pairs = list(zip(feature_names, local_values, feature_vector[0]))
    pairs.sort(key=lambda item: abs(float(item[1])), reverse=True)
    top_pairs = pairs[:3]

    explanation = [
        f"{name}: value={float(value):.2f}, impact={float(impact):.4f}" for name, impact, value in top_pairs
    ]

    return label, confidence, explanation


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}


@app.post("/signup", response_model=AuthResponse)
def signup(payload: SignupRequest) -> AuthResponse:
    email = payload.email.lower()
    existing = users_collection.find_one({"email": email})
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    users_collection.insert_one(
        {
            "name": payload.name,
            "email": email,
            "password": hash_password(payload.password),
            "created_at": datetime.now(timezone.utc),
        }
    )

    token = create_access_token(email)
    return AuthResponse(access_token=token, user_name=payload.name, email=email)


@app.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest) -> AuthResponse:
    email = payload.email.lower()
    user = users_collection.find_one({"email": email})
    if not user or not verify_password(payload.password, user["password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = create_access_token(email)
    return AuthResponse(access_token=token, user_name=user["name"], email=user["email"])


@app.post("/predict", response_model=PredictionResponse)
def predict(payload: URLRequest, user_email: EmailStr = Depends(get_current_user_email)) -> PredictionResponse:
    prediction, confidence, explanation = _predict_with_explanation(payload.url)

    history_collection.insert_one(
        {
            "user_email": user_email,
            "url": payload.url,
            "prediction": prediction,
            "confidence": confidence,
            "explanation": explanation,
            "created_at": datetime.now(timezone.utc),
        }
    )

    return PredictionResponse(
        url=payload.url,
        prediction=prediction,
        confidence=confidence,
        explanation=explanation,
    )


@app.get("/history", response_model=list[HistoryItem])
def history(user_email: EmailStr = Depends(get_current_user_email)) -> list[HistoryItem]:
    rows = list(
        history_collection.find({"user_email": user_email}, {"_id": 0, "user_email": 0, "explanation": 0}).sort(
            "created_at", -1
        )
    )
    return [HistoryItem(**row) for row in rows]

