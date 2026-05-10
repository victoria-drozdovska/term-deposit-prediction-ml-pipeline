# Fine-Tuning Guide (Final)

Last Updated: May 7, 2026

## Summary

The notebook was upgraded from a 3-model baseline to a 6-model enhanced training pipeline with 5-fold cross-validation and expanded hyperparameter search spaces.

Models included:
- Logistic Regression
- Random Forest
- Gradient Boosting
- XGBoost
- LightGBM
- Stacking Ensemble

Final winner:
- LightGBM with ROC-AUC 0.7888

---

## Final Metrics (Test Set)

| Model | ROC-AUC | Avg Precision | Recall (yes) | F1 (yes) |
|---|---:|---:|---:|---:|
| LightGBM | 0.7888 | 0.4540 | 0.4914 | 0.4973 |
| Gradient Boosting | 0.7835 | 0.4425 | 0.5474 | 0.4838 |
| XGBoost | 0.7800 | 0.4382 | 0.4897 | 0.4831 |
| Stacking Ensemble | 0.7696 | 0.4076 | 0.4534 | 0.4565 |
| Random Forest | 0.7682 | 0.3891 | 0.4418 | 0.4604 |
| Logistic Regression | 0.7593 | 0.4015 | 0.6013 | 0.3994 |

Compared with the original baseline best (0.7879), the final best improved to 0.7888.

---

## What Changed in Training

1. Cross-validation upgraded from 3-fold to 5-fold.
2. Hyperparameter ranges expanded for all base models.
3. Added advanced learners (XGBoost and LightGBM).
4. Added stacking ensemble using tuned base learners.
5. Unified model comparison table and automatic best-model selection.

---

## Required Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On macOS:
```bash
brew install libomp
```

---

## Execution Steps

1. Open and run all cells in 01_eda_and_training.ipynb.
2. Confirm artifacts exist in models/.
3. Review MLflow runs in mlruns/.
4. Start API and verify predictions.

Commands:

```bash
jupyter notebook 01_eda_and_training.ipynb
mlflow ui --backend-store-uri ./mlruns
uvicorn app:app --reload
python -m pytest -v
```

---

## Troubleshooting

Issue: pip install blocked on Homebrew Python (PEP 668)
- Use .venv and install dependencies inside that environment.

Issue: LightGBM fails to import with missing libomp
- Install libomp via Homebrew.

Issue: API returns feature-name mismatch errors
- Ensure app.py includes underscore-to-dotted column mapping before feature ordering.

---

## Status

- Enhanced training: complete
- Best model artifact: complete
- API compatibility with final model: complete
- Tests: complete (12 passed)
