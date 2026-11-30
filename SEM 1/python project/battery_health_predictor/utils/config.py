"""
Shared constants, paths, and CSS for the Battery Health Predictor app.
"""
import os

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(ROOT, "models")
PLOT_DIR = os.path.join(ROOT, "plots")
METRICS_CSV = os.path.join(ROOT, "model_comparison.csv")
IMPORTANCE_CSV = os.path.join(ROOT, "feature_importance.csv")
METADATA_JSON = os.path.join(ROOT, "metadata.json")

# ---------------------------------------------------------------------------
# Model registry
# ---------------------------------------------------------------------------
FEATURES = [
    "cycle",
    "charge_ah",
    "charge_ah_reported",
    "v_max",
    "v_min",
    "duration_s",
]

FEATURE_LABELS = {
    "cycle": "Cycle number",
    "charge_ah": "Charge capacity (Ah)",
    "charge_ah_reported": "Reported charge capacity (Ah)",
    "v_max": "Maximum voltage (V)",
    "v_min": "Minimum voltage (V)",
    "duration_s": "Cycle duration (s)",
}

MODEL_FILES = {
    "Linear Regression": "linear_regression.pkl",
    "SVR": "svr.pkl",
    "XGBoost": "xgboost.pkl",
    "Random Forest": "random_forest.pkl",
}

SCALER_FILE = "scaler.pkl"

# Models that require the StandardScaler
SCALED_MODELS = {"Linear Regression", "SVR"}

# Per-model prediction plot filenames
MODEL_PLOT_FILES = {
    "Linear Regression": "linear_regression_prediction.png",
    "SVR": "svr_prediction.png",
    "XGBoost": "xgboost_prediction.png",
    "Random Forest": "random_forest_prediction.png",
}

# ---------------------------------------------------------------------------
# Hard-coded ground-truth metrics (from project notebook)
# ---------------------------------------------------------------------------
REPORTED_METRICS = [
    {"Model": "Linear Regression", "MAE": 1.4484, "RMSE": 1.9943, "R2 Score": 0.8355},
    {"Model": "SVR",               "MAE": 0.7214, "RMSE": 1.7514, "R2 Score": 0.8731},
    {"Model": "XGBoost",           "MAE": 0.5682, "RMSE": 1.3356, "R2 Score": 0.9262},
    {"Model": "Random Forest",     "MAE": 0.4534, "RMSE": 1.1595, "R2 Score": 0.9444},
]

BEST_MODEL = "Random Forest"

# ---------------------------------------------------------------------------
# Dataset facts
# ---------------------------------------------------------------------------
DATASET_FACTS = {
    "dataset": "XJTU-2024",
    "observations": 8_976,
    "cells": 47,
    "batches": "1–5",
    "train_cells": 37,
    "test_cells": 10,
    "nominal_capacity_ah": 2.0,
    "target": "State of Health (SOH %)",
    "soh_formula": "SOH (%) = (Discharge capacity / 2.0 Ah) × 100",
}

# ---------------------------------------------------------------------------
# Plotly / colour palette
# ---------------------------------------------------------------------------
PLOTLY_TEMPLATE = "plotly_dark"
ACCENT = "#55d3b3"      # teal
ACCENT2 = "#6ce0c2"     # lighter teal
BAD_COLOR = "#e05555"   # red for worst model
GOLD_COLOR = "#f5c842"  # highlight best

MODEL_COLORS = {
    "Linear Regression": "#6495ed",
    "SVR":               "#9b8eed",
    "XGBoost":           "#f5a742",
    "Random Forest":     "#55d3b3",
}

# ---------------------------------------------------------------------------
# Global CSS injected once in app.py
# ---------------------------------------------------------------------------
GLOBAL_CSS = """
<style>
/* ── Base ──────────────────────────────────────────────────────────────── */
.stApp {
    background: radial-gradient(circle at 10% 0%, #18314b 0%, #0b1422 40%, #080e18 100%);
    color: #eaf1fa;
}

/* ── Sidebar ────────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: #0d1929;
    border-right: 1px solid #263b54;
}
[data-testid="stSidebar"] .stRadio label {
    color: #b9c9dc !important;
    font-size: 0.93rem;
}
[data-testid="stSidebar"] .stRadio label:hover {
    color: #55d3b3 !important;
}

/* ── Block container ────────────────────────────────────────────────────── */
.block-container {
    max-width: 1360px;
    padding-top: 1.4rem;
    padding-bottom: 2rem;
}

/* ── Hero banner ────────────────────────────────────────────────────────── */
.hero {
    padding: 1.8rem 2rem;
    border: 1px solid #2b435f;
    border-radius: 20px;
    background: linear-gradient(115deg, rgba(25,52,79,.96), rgba(13,27,45,.94));
    margin-bottom: 1.6rem;
}
.eyebrow {
    color: #6ce0c2;
    font-size: .74rem;
    letter-spacing: .18em;
    font-weight: 800;
    text-transform: uppercase;
    margin-bottom: .3rem;
}
.hero h1 {
    color: #f4f8ff;
    margin: .25rem 0 .4rem 0;
    font-size: 2.4rem;
    line-height: 1.15;
}
.hero p {
    color: #b9c9dc;
    margin: 0;
    font-size: 1.03rem;
    max-width: 760px;
}

/* ── Metric cards ───────────────────────────────────────────────────────── */
.metric-card {
    background: linear-gradient(145deg, #172941, #101c2e);
    border: 1px solid #2a405b;
    border-radius: 16px;
    padding: 1.1rem 1.2rem 1rem 1.2rem;
    min-height: 100px;
    height: 100%;
}
.metric-label {
    color: #8ca8c4;
    font-size: .78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: .08em;
}
.metric-value {
    color: #f3f7ff;
    font-size: 1.7rem;
    font-weight: 800;
    margin-top: .3rem;
    line-height: 1.1;
}
.metric-delta {
    font-size: .78rem;
    color: #55d3b3;
    margin-top: .18rem;
}
.metric-card-best {
    border-color: #55d3b3;
    background: linear-gradient(145deg, #183c33, #0f2520);
}

/* ── Section headers ────────────────────────────────────────────────────── */
h2, h3 { color: #eef5ff; }
.section-divider {
    height: 1px;
    background: linear-gradient(90deg, #2a405b, transparent);
    margin: 1.6rem 0;
}

/* ── Tables ─────────────────────────────────────────────────────────────── */
.dataframe { font-size: .88rem; }
thead tr th {
    background: #0d1929 !important;
    color: #6ce0c2 !important;
    border-bottom: 1px solid #2a405b !important;
}
tbody tr:hover { background: rgba(85,211,179,.07) !important; }

/* ── Info / warning callouts ────────────────────────────────────────────── */
.callout-info {
    background: rgba(85,211,179,.08);
    border-left: 3px solid #55d3b3;
    border-radius: 0 10px 10px 0;
    padding: .9rem 1.1rem;
    margin: .8rem 0;
    color: #c8e8e0;
    font-size: .91rem;
}
.callout-warn {
    background: rgba(245,167,66,.08);
    border-left: 3px solid #f5a742;
    border-radius: 0 10px 10px 0;
    padding: .9rem 1.1rem;
    margin: .8rem 0;
    color: #e8d9c0;
    font-size: .91rem;
}

/* ── Prediction result box ──────────────────────────────────────────────── */
.result-box {
    background: linear-gradient(120deg, rgba(20,78,68,.55), rgba(15,37,50,.9));
    border: 1px solid #328c77;
    border-radius: 18px;
    padding: 1.5rem 1.8rem;
    text-align: center;
    margin-top: .5rem;
}
.result-label {
    color: #6ce0c2;
    font-size: .78rem;
    letter-spacing: .14em;
    font-weight: 800;
    text-transform: uppercase;
}
.result-num {
    font-size: 3.4rem;
    font-weight: 900;
    color: #76e4c8;
    line-height: 1.1;
}
.result-unit {
    font-size: 1.3rem;
    color: #9bb0c9;
    margin-left: .2rem;
}
.result-interp {
    color: #b9c9dc;
    font-size: .93rem;
    margin-top: .6rem;
}
.result-warn {
    color: #c8b68a;
    font-size: .78rem;
    margin-top: .9rem;
    font-style: italic;
}

/* ── Health gauge bar ───────────────────────────────────────────────────── */
.gauge-track {
    background: #1a2d42;
    border-radius: 50px;
    height: 18px;
    overflow: hidden;
    margin: .7rem 0;
    border: 1px solid #2a405b;
}
.gauge-fill {
    height: 100%;
    border-radius: 50px;
    transition: width 0.6s ease;
}

/* ── Buttons ────────────────────────────────────────────────────────────── */
.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(135deg, #55d3b3, #3ab89a);
    color: #07151a;
    border: 0;
    border-radius: 10px;
    font-weight: 800;
    letter-spacing: .03em;
    transition: opacity .15s;
}
.stButton > button:hover,
.stFormSubmitButton > button:hover {
    opacity: .88;
}

/* ── Form container ─────────────────────────────────────────────────────── */
div[data-testid="stForm"] {
    background: rgba(13,25,41,.75);
    border: 1px solid #2b405a;
    border-radius: 16px;
    padding: .8rem;
}

/* ── Number inputs ──────────────────────────────────────────────────────── */
input[type="number"] {
    background: #0d1929 !important;
    color: #eaf1fa !important;
    border-color: #2a405b !important;
}

/* ── Tabs ───────────────────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent;
    gap: .4rem;
}
.stTabs [data-baseweb="tab"] {
    background: rgba(13,25,41,.6);
    border: 1px solid #2a405b;
    border-radius: 8px 8px 0 0;
    color: #9bb0c9;
}
.stTabs [aria-selected="true"] {
    background: rgba(85,211,179,.12) !important;
    border-color: #55d3b3 !important;
    color: #55d3b3 !important;
}

/* ── Footer ─────────────────────────────────────────────────────────────── */
.app-footer {
    text-align: center;
    color: #4a6580;
    font-size: .78rem;
    padding: 1.5rem 0 .5rem 0;
    border-top: 1px solid #1c2f43;
    margin-top: 2rem;
}

/* ── Badge pill ─────────────────────────────────────────────────────────── */
.badge {
    display: inline-block;
    background: rgba(85,211,179,.15);
    color: #55d3b3;
    border: 1px solid rgba(85,211,179,.35);
    border-radius: 20px;
    padding: .18rem .65rem;
    font-size: .74rem;
    font-weight: 700;
    letter-spacing: .05em;
}
.badge-warn {
    background: rgba(245,167,66,.12);
    color: #f5a742;
    border-color: rgba(245,167,66,.3);
}
</style>
"""
