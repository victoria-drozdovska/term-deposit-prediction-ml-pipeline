"""
Simple test script for the Bank Marketing Prediction API
Run this after starting the API with: uvicorn app:app --reload
"""

import os
import requests
import json

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")

print("="*70)
print("BANK MARKETING PREDICTION API — LOCAL TEST")
print("="*70)

# 1. Health check
print("\n1️⃣  HEALTH CHECK")
print("-" * 70)
try:
    resp = requests.get(f"{API_URL}/health", timeout=5)
    print(f"Status: {resp.status_code}")
    print(f"Response: {json.dumps(resp.json(), indent=2)}")
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nMake sure the API is running:")
    print("  uvicorn app:app --reload")
    exit(1)

# 2. Get sample profiles
print("\n2️⃣  SAMPLE PROFILES")
print("-" * 70)
try:
    resp = requests.get(f"{API_URL}/samples", timeout=5)
    samples = resp.json()
    print(f"Found {len(samples)} sample profiles:")
    for s in samples:
        print(f"  - {s['name']}")
except Exception as e:
    print(f"❌ Error: {e}")

# 3. Test predictions with 3 samples
print("\n3️⃣  PREDICTIONS WITH SAMPLE PROFILES")
print("=" * 70)

try:
    resp = requests.get(f"{API_URL}/samples", timeout=5)
    samples = resp.json()

    for i, sample in enumerate(samples, 1):
        print(f"\n📋 Sample {i}: {sample['name']}")
        print("-" * 70)

        # Make prediction
        pred_resp = requests.post(
            f"{API_URL}/predict",
            json=sample['profile'],
            timeout=10
        )

        if pred_resp.status_code != 200:
            print(f"❌ Error: {pred_resp.status_code}")
            print(pred_resp.text)
            continue

        result = pred_resp.json()

        # Display results
        print(f"  Probability:  {result['subscription_probability']:.1%}")
        print(f"  Prediction:   {result['prediction'].upper()}")
        print(f"  Action:       {result['recommended_action']}")
        print(f"  Confidence:   {result['confidence']}")
        print(f"  Reasoning:    {result['reasoning']}")

except Exception as e:
    print(f"❌ Error: {e}")

# 4. Test Swagger docs
print("\n4️⃣  SWAGGER DOCUMENTATION")
print("-" * 70)
print(f"Interactive API docs available at:")
print(f"  🌐 {API_URL}/docs")
print(f"  📖 {API_URL}/redoc")

print("\n" + "="*70)
print("✅ All tests completed!")
print("="*70)
