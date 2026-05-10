"""
Bank Marketing Prediction API
Simple FastAPI service for local testing 
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, Field

_STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(
    title="Bank Marketing Prediction API",
    description="Local testing API for bank term deposit predictions",
    version="0.1.0",
)

# CORS for local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model artifacts
try:
    model = joblib.load("models/best_model.pkl")
    scaler = joblib.load("models/scaler.pkl")
    label_encoders = joblib.load("models/label_encoders.pkl")
    feature_names = joblib.load("models/feature_names.pkl")
    print("✅ Model artifacts loaded")
except FileNotFoundError as e:
    print(f"❌ Error loading model: {e}")
    print("Run the training notebook first to generate model artifacts")
    raise


# ── Request/Response Models ──

class ClientProfile(BaseModel):
    """Client profile for prediction"""
    age: int = Field(..., ge=17, le=100, json_schema_extra={"example": 35})
    job: str = Field(..., json_schema_extra={"example": "admin."})
    marital: str = Field(..., json_schema_extra={"example": "married"})
    education: str = Field(..., json_schema_extra={"example": "university.degree"})
    default: str = Field(..., json_schema_extra={"example": "no"})
    housing: str = Field(..., json_schema_extra={"example": "yes"})
    loan: str = Field(..., json_schema_extra={"example": "no"})
    contact: str = Field(..., json_schema_extra={"example": "cellular"})
    month: str = Field(..., json_schema_extra={"example": "may"})
    day_of_week: str = Field(..., json_schema_extra={"example": "mon"})
    campaign: int = Field(..., ge=1, json_schema_extra={"example": 1})
    pdays: int = Field(..., ge=-1, json_schema_extra={"example": 999})
    previous: int = Field(..., ge=0, json_schema_extra={"example": 0})
    poutcome: str = Field(..., json_schema_extra={"example": "nonexistent"})
    emp_var_rate: float = Field(..., json_schema_extra={"example": 1.1})
    cons_price_idx: float = Field(..., json_schema_extra={"example": 93.994})
    cons_conf_idx: float = Field(..., json_schema_extra={"example": -36.4})
    euribor3m: float = Field(..., json_schema_extra={"example": 4.857})
    nr_employed: float = Field(..., json_schema_extra={"example": 5191.0})


class PredictionResponse(BaseModel):
    """Prediction response"""
    subscription_probability: float
    prediction: str  # "yes" or "no"
    recommended_action: str  # "CALL", "SKIP", or "DEFER"
    confidence: str  # "HIGH", "MEDIUM", "LOW"
    reasoning: str


# ── Endpoints ──

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "name": "Bank Marketing Prediction API",
        "version": "0.1.0",
        "ui": "/ui",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/ui", response_class=HTMLResponse, include_in_schema=False)
def predict_ui():
    """Single-page form to enter features and call /predict."""
    path = _STATIC_DIR / "predict.html"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="UI asset missing: static/predict.html")
    return HTMLResponse(content=path.read_text(encoding="utf-8"))


@app.head("/ui", include_in_schema=False)
def predict_ui_head():
    """Support HEAD (e.g. curl -I) for probes and quick checks."""
    path = _STATIC_DIR / "predict.html"
    if not path.is_file():
        return Response(status_code=404)
    return Response(status_code=200)


@app.get("/health")
def health():
    """Health check"""
    return {
        "status": "healthy",
        "model_loaded": True,
        "features": len(feature_names),
    }


@app.post("/predict", response_model=PredictionResponse)
def predict(client: ClientProfile):
    """
    Predict subscription probability for a client.
    
    Returns the subscription probability (0-1), a binary prediction,
    a recommended action (CALL/SKIP/DEFER), confidence level, and reasoning.
    """
    try:
        # Convert input to DataFrame
        client_data = client.model_dump()
        df = pd.DataFrame([client_data])

        # Align API names with training feature names used in the saved artifacts
        feature_aliases = {
            "emp_var_rate": "emp.var.rate",
            "cons_price_idx": "cons.price.idx",
            "cons_conf_idx": "cons.conf.idx",
            "nr_employed": "nr.employed",
        }
        df = df.rename(columns=feature_aliases)

        # Encode categorical features
        for col, le in label_encoders.items():
            if col in df.columns:
                try:
                    df[col] = le.transform(df[col].astype(str))
                except ValueError:
                    # Handle unseen labels
                    df[col] = 0

        # Ensure correct feature order
        df = df[feature_names]

        # Scale and predict
        X_scaled = scaler.transform(df.values)
        probability = float(model.predict_proba(X_scaled)[0, 1])
        prediction = "yes" if probability >= 0.5 else "no"

        # Determine action and confidence
        if probability >= 0.6:
            action = "CALL"
            confidence = "HIGH"
            reasoning = (
                f"High subscription probability ({probability:.1%}). "
                "This client is a strong candidate — prioritize outreach."
            )
        elif probability >= 0.3:
            action = "DEFER"
            confidence = "MEDIUM"
            reasoning = (
                f"Moderate subscription probability ({probability:.1%}). "
                "Consider deferring to next campaign or contact if capacity allows."
            )
        else:
            action = "SKIP"
            confidence = "LOW"
            reasoning = (
                f"Low subscription probability ({probability:.1%}). "
                "Unlikely to convert — skip to save resources."
            )

        return PredictionResponse(
            subscription_probability=round(probability, 4),
            prediction=prediction,
            recommended_action=action,
            confidence=confidence,
            reasoning=reasoning,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


# ── Sample profiles for testing ──

SAMPLES = [
    {
        "name": "Sample 1: High-probability retiree",
        "profile": {
            "age": 65, "job": "retired", "marital": "married",
            "education": "university.degree", "default": "no",
            "housing": "no", "loan": "no", "contact": "cellular",
            "month": "mar", "day_of_week": "thu", "campaign": 1,
            "pdays": 6, "previous": 2, "poutcome": "success",
            "emp_var_rate": -1.8, "cons_price_idx": 92.893,
            "cons_conf_idx": -46.2, "euribor3m": 1.313,
            "nr_employed": 5099.1,
        },
    },
    {
        "name": "Sample 2: Medium-probability manager",
        "profile": {
            "age": 42, "job": "management", "marital": "single",
            "education": "university.degree", "default": "no",
            "housing": "yes", "loan": "no", "contact": "cellular",
            "month": "jun", "day_of_week": "tue", "campaign": 2,
            "pdays": 999, "previous": 0, "poutcome": "nonexistent",
            "emp_var_rate": -1.7, "cons_price_idx": 94.055,
            "cons_conf_idx": -39.8, "euribor3m": 0.884,
            "nr_employed": 4991.6,
        },
    },
    {
        "name": "Sample 3: Low-probability blue-collar",
        "profile": {
            "age": 30, "job": "blue-collar", "marital": "married",
            "education": "basic.9y", "default": "no",
            "housing": "yes", "loan": "yes", "contact": "telephone",
            "month": "may", "day_of_week": "mon", "campaign": 5,
            "pdays": 999, "previous": 0, "poutcome": "nonexistent",
            "emp_var_rate": 1.1, "cons_price_idx": 93.994,
            "cons_conf_idx": -36.4, "euribor3m": 4.857,
            "nr_employed": 5191.0,
        },
    },
]


@app.get("/samples")
def get_samples():
    """Get sample client profiles for testing"""
    return SAMPLES


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
