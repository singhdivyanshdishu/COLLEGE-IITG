# Battery Health Predictor

**EV Battery Health Prediction Using Machine Learning**

An interactive Streamlit dashboard for exploring regression model performance on
State of Health (SOH) estimation for lithium-ion battery cells from the
[XJTU-2024](https://github.com/BMILAB/XJTU2024) battery ageing dataset.

---

## Project summary

| Property | Value |
|---|---|
| Dataset | XJTU-2024 |
| Target variable | State of Health (SOH %) |
| SOH formula | `SOH = (discharge_ah / 2.0 Ah) × 100` |
| Total observations | 8,976 |
| Battery cells | 47 (Batches 1–5) |
| Train split | 37 cells, 7,402 observations |
| Test split | 10 cells, 1,574 observations |
| Split strategy | Battery-wise (no cycle-level leakage) |

### Model performance (held-out test set)

| Rank | Model | MAE | RMSE | R² |
|---:|---|---:|---:|---:|
| 1 | **Random Forest** | **0.4534** | **1.1595** | **0.9444** |
| 2 | XGBoost | 0.5682 | 1.3356 | 0.9262 |
| 3 | SVR | 0.7214 | 1.7514 | 0.8731 |
| 4 | Linear Regression | 1.4484 | 1.9943 | 0.8355 |

---

## Application pages

| Page | Description |
|---|---|
| 🏠 Overview | Project introduction, dataset stats, best model summary |
| 📊 Model Comparison | Interactive MAE / RMSE / R² charts, ranked table, radar chart |
| 🔍 Model Insights | Actual vs predicted plots, feature importance, interpretation |
| ⚡ Live Prediction | Model selector, feature inputs, SOH gauge |
| 📋 Methodology | Dataset, SOH calculation, split strategy, algorithms, limitations |

---

## Project structure

```
battery_health_predictor/
├── app.py                      # Streamlit entry point
├── requirements.txt
├── README.md
├── .gitignore
├── model_comparison.csv        # Metric results (from notebook)
├── feature_importance.csv      # RF feature importances (from notebook)
├── metadata.json               # Project metadata
│
├── models/
│   ├── linear_regression.pkl   # Trained LinearRegression (sklearn)
│   ├── svr.pkl                 # Trained SVR (sklearn)
│   ├── xgboost.pkl             # Trained XGBRegressor (xgboost)
│   ├── random_forest.pkl       # Trained RandomForestRegressor (sklearn) ⚠️ 53 MB
│   └── scaler.pkl              # StandardScaler for LR + SVR (sklearn)
│
├── plots/
│   ├── actual_vs_predicted.png
│   ├── feature_importance.png
│   ├── linear_regression_prediction.png
│   ├── svr_prediction.png
│   ├── xgboost_prediction.png
│   ├── random_forest_prediction.png
│   └── model_comparison.png
│
├── pages/
│   ├── __init__.py
│   ├── overview.py
│   ├── model_comparison.py
│   ├── model_insights.py
│   ├── live_prediction.py
│   └── methodology.py
│
└── utils/
    ├── __init__.py
    ├── config.py               # Paths, constants, CSS
    ├── model_loader.py         # joblib loading with error handling
    ├── charts.py               # Plotly chart builders
    └── ui_helpers.py           # Reusable Streamlit components
```

---

## Local setup

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/battery-health-predictor.git
cd battery-health-predictor

# 2. Create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`.

---

## Model artifacts

### File sizes

| File | Size |
|---|---|
| `random_forest.pkl` | ~53 MB |
| `xgboost.pkl` | ~1.3 MB |
| `svr.pkl` | ~271 KB |
| `linear_regression.pkl` | ~1 KB |
| `scaler.pkl` | ~1 KB |

### ⚠️ Large file warning — Git LFS required for Random Forest

`random_forest.pkl` is 53 MB. GitHub's default file size limit is 100 MB, but
files over 50 MB receive a warning and may be blocked in future. Use
[Git LFS](https://git-lfs.github.com/) to track it safely:

```bash
# Install Git LFS (once per machine)
git lfs install

# Track pkl files > 50 MB
git lfs track "models/random_forest.pkl"
git add .gitattributes
git add models/random_forest.pkl
git commit -m "Add Random Forest model via Git LFS"
```

Alternatively, host large model files on an external store (S3, GCS, Hugging Face Hub)
and add a download step in the app. If the file is absent, the app shows a graceful
error and disables the Live Prediction page for that model only.

### Scaler

`scaler.pkl` is a `StandardScaler` fitted on the 7,402 training observations.
It is required for **Linear Regression** and **SVR** only. XGBoost and Random
Forest use raw features.

If `scaler.pkl` is missing, export it from the project notebook:

```python
import joblib
joblib.dump(scaler, "models/scaler.pkl")
```

---

## Streamlit Community Cloud deployment

1. Push this repository to GitHub (including all files in `models/` and `plots/`).
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Select your repository, branch (`main`), and set the main file path to `app.py`.
4. Click **Deploy**.

Streamlit Cloud installs dependencies from `requirements.txt` automatically.

> **Git LFS on Streamlit Cloud:** Streamlit Cloud supports Git LFS. Ensure LFS
> is configured before pushing if `random_forest.pkl` is tracked via LFS.

> **Memory:** The Random Forest model has 300 trees with max_depth 15. Loading
> it on Streamlit Cloud's free tier (1 GB RAM) may be slow on cold start. The
> model is cached with `@st.cache_resource` so subsequent loads within the same
> session are fast.

---

## Dependencies

```
streamlit>=1.35
pandas>=2.0
numpy>=1.26
scikit-learn>=1.3
joblib>=1.3
plotly>=5.18
xgboost>=2.0
```

Trained models were serialised with **scikit-learn 1.6.1** and **xgboost 2.x**.
Loading with scikit-learn 1.9.x will produce an `InconsistentVersionWarning`
(suppressed in the app) but does not cause functional errors.

---

## Academic disclaimer

This is an academic research prototype built for a machine-learning course project.
Predictions are model estimates derived from laboratory ageing experiments under
controlled conditions. Do not use this tool for safety decisions, warranty claims,
or battery replacement actions without independent verification by qualified engineers.
# EV_Battery_SOH_Prediction
