# Bank Marketing Campaign ML Model: Project Documentation

---

## Executive Summary

This project implements an end-to-end machine learning solution to predict whether a bank client will subscribe to a term deposit. The solution includes:
- Reproducible model training with MLflow tracking.
- A production-style REST API using FastAPI.
- Docker containerization for portability.
- Automated API testing with pytest.
- Cloud deployment instructions for AWS, Azure, and GCP.

The enhanced training pipeline evaluates 6 models and selects LightGBM as the final winner.

Final selected model metrics (test set):
- ROC-AUC: 0.7888
- Avg Precision: 0.4540
- Recall (yes): 0.4914
- F1 (yes): 0.4973

---

## 1. Project Objectives

1. Build a reproducible ML pipeline from raw public data to deployable model artifacts.
2. Track experiments and hyperparameters for repeatability.
3. Expose prediction capability via REST API with interactive docs.
4. Containerize and prepare for cloud deployment.
5. Provide automated tests and comprehensive documentation.

---

## 2. Dataset and Problem Statement

Dataset source:
- UCI Bank Marketing dataset (public dataset)

Core problem:
- Binary classification: predict if client subscribes to term deposit (yes/no).

Dataset characteristics:
- Total records: 41,188
- Initial class imbalance: about 11.3 percent positive class
- Original features: 21 including target
- Final model input features: 19

Leakage handling:
- Dropped duration because it is only known after a call and would leak target information.

---

## 3. End-to-End Pipeline

The notebook pipeline in 01_eda_and_training.ipynb performs:
1. Data loading and exploratory analysis.
2. Feature engineering and label encoding.
3. Stratified train/test split.
4. SMOTE balancing on training data only.
5. Standard scaling.
6. Enhanced model tuning and comparison.
7. Best model selection and artifact persistence.

Persisted artifacts:
- models/best_model.pkl
- models/scaler.pkl
- models/label_encoders.pkl
- models/feature_names.pkl

Experiment logs:
- mlruns/

### 3.1 System architecture and deployment flow

The diagram below summarizes how training artifacts, source control, container images, and the public API fit together. (If your PDF exporter does not render Mermaid, use the bullet summary underneath.)

```mermaid
flowchart TB
  subgraph train["Training & reproducibility"]
    DS["UCI Bank Marketing data"]
    NB["01_eda_and_training.ipynb"]
    MF["MLflow tracking ./mlruns"]
    ART["models/*.pkl artifacts"]
  end
  subgraph repo["Source control"]
    GH["GitHub repository"]
  end
  subgraph images["Container images"]
    GHCR["GHCR: ghcr.io/.../bank-marketing-campaign-ml-model"]
    GAR["GCP Artifact Registry optional"]
  end
  subgraph cloud["Public cloud"]
    RUN["Cloud Run: bank-marketing-api"]
  end
  subgraph clients["Consumers"]
    UI["Browser /ui sample app"]
    SW["Swagger /docs"]
    CURL["REST POST /predict"]
  end
  DS --> NB
  NB --> MF
  NB --> ART
  NB --> GH
  ART --> GH
  GH --> GHCR
  GH --> GAR
  GHCR --> RUN
  GAR --> RUN
  RUN --> UI
  RUN --> SW
  RUN --> CURL
```

**Narrative (same content as the figure):** Raw data and the notebook produce tracked experiments (MLflow) and serialized model artifacts. The FastAPI service loads those artifacts at startup. The Dockerfile packages the API; images are published to **GitHub Container Registry** via GitHub Actions and were also built to **Google Artifact Registry** for deployment. **Google Cloud Run** runs the container with scale-to-zero (`min-instances` 0). End users call **`/ui`** (HTML form), **`/docs`** (OpenAPI), or **`/predict`** directly.

---

## 4. Modeling Approach

### 4.1 Evaluated Models

Base models:
- Logistic Regression
- Random Forest
- Gradient Boosting

Advanced models:
- XGBoost
- LightGBM

Ensemble:
- Stacking Ensemble

### 4.2 Validation and Search Strategy

- Cross-validation: StratifiedKFold with 5 folds
- Hyperparameter tuning: RandomizedSearchCV
- Scoring objective during tuning: ROC-AUC

### 4.3 Final Ranking (Test ROC-AUC)

1. LightGBM: 0.7888
2. Gradient Boosting: 0.7835
3. XGBoost: 0.7800
4. Stacking Ensemble: 0.7696
5. Random Forest: 0.7682
6. Logistic Regression: 0.7593

Final selected model:
- LightGBM

---

## 5. Reproducibility and MLflow

Reproducibility controls:
- Fixed random_state values.
- Pinned dependency versions in requirements.txt.
- Serialized preprocessing artifacts with model.
- Experiment tracking with MLflow.

Tracked items:
- Hyperparameters for each tuned model.
- CV and test metrics.
- Run-level metadata and model artifacts.

---

## 6. API Implementation

API file:
- app.py

Framework:
- FastAPI

Endpoints:
- GET /
- GET /health
- GET /ui (browser prediction form; static HTML)
- HEAD /ui (supports simple HTTP probes)
- POST /predict
- GET /samples
- GET /docs
- GET /redoc

Prediction response includes:
- subscription_probability
- prediction
- recommended_action
- confidence
- reasoning

Important implementation detail:
- API input field names with underscores are mapped to dotted training feature names before inference.

---

## 7. Testing and Quality Assurance

Automated tests:
- test_api_pytest.py
- 12 tests currently passing

Manual test script:
- test_api.py

Run tests:
```bash
source .venv/bin/activate
python -m pytest -v
```

Current result:
- 12 passed

---

## 8. Containerization

Container artifacts:
- Dockerfile
- docker-compose.yml

Container goals:
- Portability across environments.
- Isolation of runtime dependencies.
- Repeatable local and cloud execution.

Local run example:
```bash
docker build -t bank-marketing-api:latest .
docker run -p 8000:8000 bank-marketing-api:latest
```

---

## 9. Cloud Deployment Plan

Detailed cloud instructions are provided in DEPLOYMENT_GUIDE.md for:
- AWS (ECR + ECS)
- Azure (ACR + ACI)
- Google Cloud Run

**Implemented deployment (Google Cloud Run):**

- **Region:** `us-central1`
- **Service:** `bank-marketing-api`
- **Cost control:** `--min-instances 0` (scale to zero when idle), `--max-instances 1` cap

The API process respects the `PORT` environment variable set by Cloud Run. GitHub Actions additionally publishes an image to **GHCR** for portability (see `README.md`).

---

## 10. Source Control and Project Structure

Version control:
- Git + GitHub workflow documented in GITHUB_SETUP.md

Core files:
- 01_eda_and_training.ipynb
- app.py
- test_api.py
- test_api_pytest.py
- Dockerfile
- docker-compose.yml
- requirements.txt
- README.md
- DEPLOYMENT_GUIDE.md

---

## 11. Issues Encountered and Resolutions

1. Class imbalance
- Issue: severe skew toward no class.
- Resolution: SMOTE applied only to training split.

2. Data leakage risk
- Issue: duration feature leaks target context.
- Resolution: dropped duration in preprocessing.

3. Homebrew pip restrictions on macOS (PEP 668)
- Issue: global pip install blocked in externally managed environment.
- Resolution: used project virtual environment (.venv).

4. LightGBM runtime dependency on macOS
- Issue: missing libomp caused import error.
- Resolution: installed libomp via Homebrew.

5. API inference schema mismatch
- Issue: model expected dotted feature names but API accepted underscore fields.
- Resolution: added explicit column rename mapping before feature ordering.

---

## 12. Setup Instructions

### Local setup

```bash
git clone https://github.com/YOUR_USERNAME/Bank-Marketing-Campaign-ML-Model.git
cd Bank-Marketing-Campaign-ML-Model
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On macOS for LightGBM:
```bash
brew install libomp
```

### Train model artifacts

```bash
jupyter notebook 01_eda_and_training.ipynb
# Execute all cells
```

### Run API

```bash
uvicorn app:app --reload
```

### Run tests

```bash
python -m pytest -v
```

---

## 13. Evidence Summary for Rubric

Already complete:
- MLflow usage
- REST API with Swagger
- Docker containerization
- Container registry (GHCR workflow + GCP Artifact Registry image reference)
- Public Cloud Run deployment with HTTPS
- Sample end-user application (`/ui`) and three JSON profiles (`/samples`)
- Automated tests (pytest)
- Documentation including architecture diagram (Section 3.1)

Verified at documentation time (replace dates/screenshots as needed for Canvas):
- `GET .../health` returned `healthy` with `features: 19`
- `POST .../predict` for each of the three `/samples` profiles returned 200 with **CALL**, **DEFER**, and **SKIP** recommendations respectively

Remaining instructor-specific deliverables:
- Export this document to the required PDF/DOCX length (5–7+ pages recommended)
- Embed screenshots of `/ui` predictions and Cloud Run scaling settings
- Upload screencast per assignment instructions

---

## 14. Future Improvements

1. Calibrate probability thresholds by business objective.
2. Add drift monitoring for production data shifts.
3. Add CI workflow for tests and linting on pull requests.
4. Expand explainability with SHAP report artifacts.
5. Evaluate threshold tuning for precision/recall trade-offs.

---

## 15. References

- UCI Machine Learning Repository: Bank Marketing dataset
- FastAPI documentation
- MLflow documentation
- XGBoost documentation
- LightGBM documentation
- Scikit-learn model persistence guidance
