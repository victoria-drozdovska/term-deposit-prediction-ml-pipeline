# Bank Marketing Campaign ML Model

A machine learning pipeline that predicts whether a bank client will subscribe to a term deposit. Trained on the UCI Bank Marketing dataset, served via a FastAPI REST API, and containerized for cloud deployment.

## Setup

Requires Python 3.10+. On macOS with Homebrew Python, use a virtual environment to avoid PEP 668 restrictions.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

If you are on macOS and plan to use LightGBM, install OpenMP first:

```bash
brew install libomp
```

## Training

Open and run all cells in the notebook:

```bash
jupyter notebook 01_eda_and_training.ipynb
```

The notebook downloads the UCI dataset, runs EDA, applies SMOTE balancing, trains 6 models with 5-fold cross-validation, tracks everything with MLflow, and saves the best model to `models/`.

Training takes roughly 25-30 minutes.

### Model results (test set)

| Model | ROC-AUC | Avg Precision | Recall (yes) | F1 (yes) |
|---|---|---|---|---|
| LightGBM | 0.7888 | 0.4540 | 0.4914 | 0.4973 |
| Gradient Boosting | 0.7835 | 0.4425 | 0.5474 | 0.4838 |
| XGBoost | 0.7800 | 0.4382 | 0.4897 | 0.4831 |
| Stacking Ensemble | 0.7696 | 0.4076 | 0.4534 | 0.4565 |
| Random Forest | 0.7682 | 0.3891 | 0.4418 | 0.4604 |
| Logistic Regression | 0.7593 | 0.4015 | 0.6013 | 0.3994 |

Best model: LightGBM (ROC-AUC 0.7888).

### MLflow UI

After training, view all runs:

```bash
mlflow ui --backend-store-uri ./mlruns
```

Open `http://localhost:5000` to compare hyperparameters and metrics across all 6 models.

## Running the API

```bash
uvicorn app:app --reload
```

The API starts at `http://127.0.0.1:8000`.

### Endpoints

| Method | Path | Description |
|---|---|---|
| GET | /health | Health check |
| POST | /predict | Predict subscription probability |
| GET | /samples | Three sample client profiles |
| GET | /ui | Browser-based prediction form |
| GET | /docs | Swagger UI |
| GET | /redoc | ReDoc |

### Example prediction request

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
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
    "nr_employed": 5191.0
  }'
```

Response:

```json
{
  "subscription_probability": 0.623,
  "prediction": "yes",
  "recommended_action": "CALL",
  "confidence": "HIGH",
  "reasoning": "High subscription probability (62.3%). Prioritize outreach."
}
```

## Testing

```bash
python -m pytest -v
```

12 tests cover health check, prediction validation, input edge cases, output structure, and business logic.

There is also a manual smoke test script:

```bash
python test_api.py
```

## Docker

Build and run locally:

```bash
docker build -t bank-marketing-api:latest .
docker run -p 8000:8000 bank-marketing-api:latest
```

Or with Docker Compose:

```bash
docker compose up --build
```

A GitHub Actions workflow at `.github/workflows/docker-publish.yml` builds and publishes the image to GitHub Container Registry on every push to `main`.

## Cloud Deployment

See `DEPLOYMENT_GUIDE.md` for step-by-step instructions for AWS (ECS), Azure (ACI), and Google Cloud Run.

## Project Structure

```
.
├── 01_eda_and_training.ipynb   # EDA, preprocessing, model training, MLflow tracking
├── app.py                      # FastAPI prediction service
├── test_api.py                 # Manual smoke test script
├── test_api_pytest.py          # Automated pytest suite (12 tests)
├── requirements.txt            # Python dependencies
├── Dockerfile
├── docker-compose.yml
├── DEPLOYMENT_GUIDE.md         # Cloud deployment instructions (AWS, Azure, GCP)
├── FINE_TUNING_GUIDE.md        # Training pipeline details and troubleshooting
├── FinalProject.md             # Full project documentation
├── models/
│   ├── best_model.pkl          # Saved LightGBM model
│   ├── scaler.pkl
│   ├── label_encoders.pkl
│   └── feature_names.pkl
└── static/
    └── predict.html            # Browser prediction UI
```

## Input Features (19)

Client demographics: `age`, `job`, `marital`, `education`, `default`, `housing`, `loan`

Contact info: `contact`, `month`, `day_of_week`

Campaign details: `campaign`, `pdays`, `previous`, `poutcome`

Economic indicators: `emp_var_rate`, `cons_price_idx`, `cons_conf_idx`, `euribor3m`, `nr_employed`

## Dataset

- Source: [UCI Bank Marketing Dataset](https://archive.ics.uci.edu/ml/datasets/bank+marketing)
- 41,188 records, 11.3% positive class
- 80/20 stratified train/test split
- SMOTE applied to training set only
- `duration` dropped to prevent data leakage

## Dependencies

| Category | Libraries |
|---|---|
| ML | scikit-learn, XGBoost, LightGBM, imbalanced-learn |
| Experiment tracking | MLflow |
| API | FastAPI, Uvicorn, Pydantic |
| Testing | pytest, requests |
| Data | pandas, numpy |
| Visualization | matplotlib, seaborn |

## References

- [UCI Bank Marketing Dataset](https://archive.ics.uci.edu/ml/datasets/bank+marketing)
- [FastAPI](https://fastapi.tiangolo.com/)
- [MLflow](https://mlflow.org/)
- [LightGBM](https://lightgbm.readthedocs.io/)
- [XGBoost](https://xgboost.readthedocs.io/)
