"""
Test suite for Bank Marketing Prediction API
Run with: pytest -v
"""

import pytest
import pandas as pd
import numpy as np
from fastapi.testclient import TestClient
from app import app, ClientProfile

# ────────────────────────────────────────────────────────────────────────────────
# Test Client Setup
# ────────────────────────────────────────────────────────────────────────────────

client = TestClient(app)


# ────────────────────────────────────────────────────────────────────────────────
# Test: Health Check Endpoint
# ────────────────────────────────────────────────────────────────────────────────

def test_health_check():
    """Test that health check endpoint returns 200 and expected structure"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"] == "healthy"
    assert "model_loaded" in data
    assert data["model_loaded"] is True
    assert "features" in data
    assert data["features"] == 19


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data


# ────────────────────────────────────────────────────────────────────────────────
# Test: Prediction Endpoint
# ────────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_profile():
    """Fixture: Sample client profile for testing"""
    return {
        "age": 35,
        "job": "admin.",
        "marital": "married",
        "education": "university.degree",
        "default": "no",
        "housing": "yes",
        "loan": "no",
        "contact": "cellular",
        "month": "may",
        "day_of_week": "mon",
        "campaign": 1,
        "pdays": 999,
        "previous": 0,
        "poutcome": "nonexistent",
        "emp_var_rate": 1.1,
        "cons_price_idx": 93.994,
        "cons_conf_idx": -36.4,
        "euribor3m": 4.857,
        "nr_employed": 5191.0,
    }


def test_predict_valid_input(sample_profile):
    """Test prediction endpoint with valid input"""
    response = client.post("/predict", json=sample_profile)
    assert response.status_code == 200
    data = response.json()
    
    # Verify response structure
    assert "subscription_probability" in data
    assert "prediction" in data
    assert "recommended_action" in data
    assert "confidence" in data
    assert "reasoning" in data
    
    # Verify data types and ranges
    assert isinstance(data["subscription_probability"], float)
    assert 0 <= data["subscription_probability"] <= 1
    assert data["prediction"] in ["yes", "no"]
    assert data["recommended_action"] in ["CALL", "SKIP", "DEFER"]
    assert data["confidence"] in ["HIGH", "MEDIUM", "LOW"]


def test_predict_multiple_profiles(sample_profile):
    """Test predictions with different inputs"""
    profiles = [
        {**sample_profile, "age": 25, "job": "technician"},
        {**sample_profile, "age": 65, "job": "retired"},
        {**sample_profile, "age": 45, "job": "services"},
    ]
    
    for profile in profiles:
        response = client.post("/predict", json=profile)
        assert response.status_code == 200


def test_predict_invalid_age():
    """Test prediction with invalid age (below minimum)"""
    invalid_profile = {
        "age": 10,  # Too young (min: 17)
        "job": "admin.",
        "marital": "married",
        "education": "university.degree",
        "default": "no",
        "housing": "yes",
        "loan": "no",
        "contact": "cellular",
        "month": "may",
        "day_of_week": "mon",
        "campaign": 1,
        "pdays": 999,
        "previous": 0,
        "poutcome": "nonexistent",
        "emp_var_rate": 1.1,
        "cons_price_idx": 93.994,
        "cons_conf_idx": -36.4,
        "euribor3m": 4.857,
        "nr_employed": 5191.0,
    }
    
    response = client.post("/predict", json=invalid_profile)
    assert response.status_code == 422  # Validation error


def test_predict_missing_field():
    """Test prediction with missing required field"""
    incomplete_profile = {
        "age": 35,
        "job": "admin.",
        # Missing other required fields
    }
    
    response = client.post("/predict", json=incomplete_profile)
    assert response.status_code == 422  # Validation error


def test_predict_probability_matches_prediction(sample_profile):
    """Test that probability and prediction are logically consistent"""
    response = client.post("/predict", json=sample_profile)
    data = response.json()
    
    prob = data["subscription_probability"]
    pred = data["prediction"]
    
    # Probability should guide prediction
    if prob >= 0.5:
        assert pred == "yes", "Prediction should be 'yes' when probability >= 0.5"
    else:
        assert pred == "no", "Prediction should be 'no' when probability < 0.5"


# ────────────────────────────────────────────────────────────────────────────────
# Test: Samples Endpoint
# ────────────────────────────────────────────────────────────────────────────────

def test_samples_endpoint():
    """Test that samples endpoint returns valid sample data"""
    response = client.get("/samples")
    assert response.status_code == 200
    samples = response.json()
    
    assert isinstance(samples, list)
    assert len(samples) >= 3
    
    for sample in samples:
        assert "name" in sample
        assert "profile" in sample
        assert isinstance(sample["profile"], dict)


# ────────────────────────────────────────────────────────────────────────────────
# Test: Swagger/ReDoc Endpoints
# ────────────────────────────────────────────────────────────────────────────────

def test_swagger_docs():
    """Test that Swagger docs are accessible"""
    response = client.get("/docs")
    assert response.status_code == 200


def test_redoc_docs():
    """Test that ReDoc docs are accessible"""
    response = client.get("/redoc")
    assert response.status_code == 200


# ────────────────────────────────────────────────────────────────────────────────
# Test: Data Validation
# ────────────────────────────────────────────────────────────────────────────────

def test_client_profile_validation():
    """Test ClientProfile pydantic validation"""
    # Valid profile should not raise error
    valid_profile = ClientProfile(
        age=35,
        job="admin.",
        marital="married",
        education="university.degree",
        default="no",
        housing="yes",
        loan="no",
        contact="cellular",
        month="may",
        day_of_week="mon",
        campaign=1,
        pdays=999,
        previous=0,
        poutcome="nonexistent",
        emp_var_rate=1.1,
        cons_price_idx=93.994,
        cons_conf_idx=-36.4,
        euribor3m=4.857,
        nr_employed=5191.0,
    )
    assert valid_profile.age == 35


def test_negative_campaign():
    """Test that negative campaign count is rejected"""
    with pytest.raises(ValueError):
        ClientProfile(
            age=35,
            job="admin.",
            marital="married",
            education="university.degree",
            default="no",
            housing="yes",
            loan="no",
            contact="cellular",
            month="may",
            day_of_week="mon",
            campaign=-1,  # Invalid: must be >= 1
            pdays=999,
            previous=0,
            poutcome="nonexistent",
            emp_var_rate=1.1,
            cons_price_idx=93.994,
            cons_conf_idx=-36.4,
            euribor3m=4.857,
            nr_employed=5191.0,
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
