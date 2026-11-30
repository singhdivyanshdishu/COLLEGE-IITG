"""
Model and artifact loading utilities.

All functions return (object, error_message). If loading succeeds,
error_message is None. If it fails, object is None and error_message
explains the problem.
"""
import os
import warnings
import joblib
import pandas as pd
import streamlit as st

from utils.config import (
    MODEL_DIR,
    MODEL_FILES,
    SCALER_FILE,
    METRICS_CSV,
    IMPORTANCE_CSV,
    REPORTED_METRICS,
    FEATURES,
)


# ---------------------------------------------------------------------------
# Low-level loader (cached per path)
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner=False)
def _load_pkl(path: str):
    """Load a pickle file and suppress sklearn version warnings."""
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=UserWarning)
        warnings.filterwarnings("ignore", message=".*InconsistentVersionWarning.*")
        return joblib.load(path)


# ---------------------------------------------------------------------------
# Public loaders
# ---------------------------------------------------------------------------

def load_model(model_name: str):
    """
    Load a trained model by display name.

    Returns
    -------
    (model, None)   on success
    (None, str)     on failure, with an informative error string
    """
    if model_name not in MODEL_FILES:
        return None, f"Unknown model name: '{model_name}'."

    path = os.path.join(MODEL_DIR, MODEL_FILES[model_name])
    if not os.path.exists(path):
        return None, (
            f"Model file not found: `models/{MODEL_FILES[model_name]}`.\n\n"
            "Copy the file from your `battery_health_project/models/` export "
            "and place it in the `models/` folder."
        )
    try:
        return _load_pkl(path), None
    except Exception as exc:
        return None, f"Failed to load `{MODEL_FILES[model_name]}`: {exc}"


def load_scaler():
    """
    Load the StandardScaler used for Linear Regression and SVR.

    Returns
    -------
    (scaler, None)   on success
    (None, str)      on failure
    """
    path = os.path.join(MODEL_DIR, SCALER_FILE)
    if not os.path.exists(path):
        return None, (
            "Scaler file not found: `models/scaler.pkl`.\n\n"
            "The StandardScaler was not saved in the original notebook. "
            "Re-run the notebook's data pipeline and add:\n\n"
            "```python\n"
            "import joblib\n"
            "joblib.dump(scaler, 'models/scaler.pkl')\n"
            "```"
        )
    try:
        return _load_pkl(path), None
    except Exception as exc:
        return None, f"Failed to load scaler: {exc}"


def load_metrics() -> pd.DataFrame:
    """
    Return the model comparison DataFrame.

    Falls back to the hard-coded ground-truth values if the CSV is missing.
    """
    if os.path.exists(METRICS_CSV):
        try:
            df = pd.read_csv(METRICS_CSV)
            # Normalise column names: drop Rank if present
            df = df[["Model", "MAE", "RMSE", "R2 Score"]].copy()
            return df
        except Exception:
            pass
    return pd.DataFrame(REPORTED_METRICS)


def load_feature_importance() -> pd.DataFrame | None:
    """Return feature importance DataFrame or None if unavailable."""
    if os.path.exists(IMPORTANCE_CSV):
        try:
            df = pd.read_csv(IMPORTANCE_CSV)
            if {"Feature", "Importance"}.issubset(df.columns):
                return df.sort_values("Importance", ascending=False)
        except Exception:
            pass
    return None


def model_status() -> dict[str, dict]:
    """
    Return a status dict for every model and the scaler.

    Each key is a model name (or 'scaler'), value is:
      {"path": str, "exists": bool, "size_mb": float | None}
    """
    status = {}
    for name, fname in MODEL_FILES.items():
        p = os.path.join(MODEL_DIR, fname)
        exists = os.path.exists(p)
        status[name] = {
            "path": p,
            "filename": fname,
            "exists": exists,
            "size_mb": round(os.path.getsize(p) / 1_048_576, 4) if exists else None,
        }
    p = os.path.join(MODEL_DIR, SCALER_FILE)
    exists = os.path.exists(p)
    status["scaler"] = {
        "path": p,
        "filename": SCALER_FILE,
        "exists": exists,
        "size_mb": round(os.path.getsize(p) / 1_048_576, 4) if exists else None,
    }
    return status


def predict(model_name: str, feature_values: dict) -> tuple[float | None, str | None]:
    """
    Run a prediction for the given model and feature dict.

    Parameters
    ----------
    model_name     : one of MODEL_FILES.keys()
    feature_values : {feature_name: float, ...} in FEATURES order

    Returns
    -------
    (soh_percent, None)  on success
    (None, error_str)    on failure
    """
    import numpy as np

    # Validate keys
    missing = [f for f in FEATURES if f not in feature_values]
    if missing:
        return None, f"Missing input features: {missing}"

    model, err = load_model(model_name)
    if err:
        return None, err

    # Build input row in correct feature order
    row = [[feature_values[f] for f in FEATURES]]

    if model_name in {"Linear Regression", "SVR"}:
        scaler, err = load_scaler()
        if err:
            return None, err
        try:
            row = scaler.transform(row)
        except Exception as exc:
            return None, f"Scaler transform failed: {exc}"

    try:
        pred = float(model.predict(row)[0])
        return pred, None
    except Exception as exc:
        return None, f"Prediction failed: {exc}"
