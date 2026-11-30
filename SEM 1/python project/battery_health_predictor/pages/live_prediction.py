"""
Live SOH Prediction page — model selector, feature inputs, prediction output.
"""
import os
import streamlit as st
import pandas as pd

from utils.config import (
    MODEL_FILES,
    FEATURES,
    FEATURE_LABELS,
    SCALED_MODELS,
    MODEL_DIR,
    SCALER_FILE,
    BEST_MODEL,
)
from utils.model_loader import predict, model_status
from utils.charts import soh_gauge
from utils.ui_helpers import (
    hero_banner,
    callout,
    section_divider,
    app_footer,
    badge,
)


# ---------------------------------------------------------------------------
# Default / typical feature values derived from dataset description
# ---------------------------------------------------------------------------
FEATURE_DEFAULTS = {
    "cycle":               100,
    "charge_ah":           1.85,
    "charge_ah_reported":  1.85,
    "v_max":               4.20,
    "v_min":               2.50,
    "duration_s":          7000.0,
}

FEATURE_MINS = {
    "cycle":               1,
    "charge_ah":           0.0,
    "charge_ah_reported":  0.0,
    "v_max":               0.0,
    "v_min":               0.0,
    "duration_s":          0.0,
}

FEATURE_MAXS = {
    "cycle":               10000,
    "charge_ah":           5.0,
    "charge_ah_reported":  5.0,
    "v_max":               6.0,
    "v_min":               6.0,
    "duration_s":          500_000.0,
}

FEATURE_FORMATS = {
    "cycle":               "%d",
    "charge_ah":           "%.4f",
    "charge_ah_reported":  "%.4f",
    "v_max":               "%.4f",
    "v_min":               "%.4f",
    "duration_s":          "%.1f",
}

FEATURE_HELP = {
    "cycle":               "Cycle index (1 = first charge/discharge cycle).",
    "charge_ah":           "Measured charge capacity in Amp-hours during this cycle.",
    "charge_ah_reported":  "BMS-reported charge capacity in Amp-hours.",
    "v_max":               "Maximum cell voltage recorded during this cycle (V).",
    "v_min":               "Minimum cell voltage recorded during this cycle (V).",
    "duration_s":          "Total elapsed time for charge + discharge in seconds.",
}


def _soh_interpretation(soh: float) -> tuple[str, str]:
    """Return (label, description) for a SOH value."""
    if soh >= 90:
        return "Excellent", "The cell is in excellent condition. Capacity fade is minimal."
    elif soh >= 75:
        return "Good", "The cell is performing well. Normal operation is expected."
    elif soh >= 60:
        return "Moderate", "Moderate degradation. Consider monitoring more frequently."
    elif soh >= 40:
        return "Degraded", "Significant capacity loss. Plan for replacement in the near term."
    else:
        return "Critical", "Severe degradation. The cell may need immediate assessment."


def render() -> None:
    hero_banner(
        eyebrow="Live prediction · State of Health estimation",
        title="Live SOH Prediction",
        body=(
            "Select one of the four trained models and enter cycle-level measurements "
            "to obtain an estimated <strong>State of Health</strong>. "
            "This tool accepts the same six features the models were trained on."
        ),
    )

    # ── Artifact status check ────────────────────────────────────────────────
    status = model_status()
    missing_models = [n for n, s in status.items() if not s["exists"] and n != "scaler"]
    scaler_missing = not status["scaler"]["exists"]

    if missing_models:
        callout(
            f"⚠️ The following model files are missing and cannot be used for prediction: "
            f"<strong>{', '.join(missing_models)}</strong>. "
            "Copy the <code>.pkl</code> files from your project export into the "
            "<code>models/</code> folder.",
            kind="warn",
        )

    available_models = [n for n in MODEL_FILES if status[n]["exists"]]
    if not available_models:
        st.error("No model files are available. Please add model artifacts to the `models/` folder.")
        app_footer()
        return

    section_divider()

    # ── Model selector ───────────────────────────────────────────────────────
    st.markdown("### Step 1 — select a model")

    default_idx = available_models.index(BEST_MODEL) if BEST_MODEL in available_models else 0
    selected_model = st.selectbox(
        "Prediction model",
        options=available_models,
        index=default_idx,
        help="Random Forest and XGBoost use raw (unscaled) features. "
             "Linear Regression and SVR require the saved StandardScaler.",
    )

    # Model info row
    col_info1, col_info2, col_info3 = st.columns(3)
    model_metrics = {}
    try:
        from utils.model_loader import load_metrics
        mdf = load_metrics()
        row = mdf[mdf["Model"] == selected_model].iloc[0]
        model_metrics = row.to_dict()
    except Exception:
        pass

    with col_info1:
        needs_scaler = selected_model in SCALED_MODELS
        scaler_txt = "Requires scaler ✓" if needs_scaler else "No scaler needed"
        scaler_ok = (not needs_scaler) or (not scaler_missing)
        st.markdown(
            f'<div style="color:#8ca8c4;font-size:.8rem;font-weight:600;">SCALING</div>'
            f'<div style="color:{"#55d3b3" if scaler_ok else "#f5a742"};font-size:.95rem;">'
            f'{scaler_txt}</div>',
            unsafe_allow_html=True,
        )
    with col_info2:
        if model_metrics:
            st.markdown(
                f'<div style="color:#8ca8c4;font-size:.8rem;font-weight:600;">RMSE (test)</div>'
                f'<div style="color:#f3f7ff;font-size:.95rem;">{model_metrics["RMSE"]:.4f} pp</div>',
                unsafe_allow_html=True,
            )
    with col_info3:
        if model_metrics:
            st.markdown(
                f'<div style="color:#8ca8c4;font-size:.8rem;font-weight:600;">R² (test)</div>'
                f'<div style="color:#f3f7ff;font-size:.95rem;">{model_metrics["R2 Score"]:.4f}</div>',
                unsafe_allow_html=True,
            )

    if needs_scaler and scaler_missing:
        callout(
            "⚠️ <code>models/scaler.pkl</code> is not present. "
            "Linear Regression and SVR cannot predict without the saved StandardScaler. "
            "Re-run the notebook's data pipeline and export the scaler.",
            kind="warn",
        )

    section_divider()

    # ── Feature inputs ───────────────────────────────────────────────────────
    st.markdown("### Step 2 — enter cycle measurements")

    with st.form("predict_form", clear_on_submit=False):
        col_a, col_b = st.columns(2, gap="large")

        inputs = {}
        feature_pairs = [
            ("cycle",              col_a),
            ("charge_ah",         col_a),
            ("charge_ah_reported", col_a),
            ("v_max",              col_b),
            ("v_min",              col_b),
            ("duration_s",        col_b),
        ]

        for feat, col in feature_pairs:
            with col:
                is_int = feat == "cycle"
                if is_int:
                    inputs[feat] = st.number_input(
                        FEATURE_LABELS[feat],
                        min_value=FEATURE_MINS[feat],
                        max_value=FEATURE_MAXS[feat],
                        value=FEATURE_DEFAULTS[feat],
                        step=1,
                        help=FEATURE_HELP[feat],
                    )
                else:
                    inputs[feat] = st.number_input(
                        FEATURE_LABELS[feat],
                        min_value=float(FEATURE_MINS[feat]),
                        max_value=float(FEATURE_MAXS[feat]),
                        value=float(FEATURE_DEFAULTS[feat]),
                        format=FEATURE_FORMATS[feat],
                        help=FEATURE_HELP[feat],
                    )

        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button(
            f"⚡ Predict SOH with {selected_model}",
            width="stretch",
        )

    # ── Validation and prediction ────────────────────────────────────────────
    if submitted:
        # Input validation
        errors = []
        if inputs["charge_ah"] <= 0:
            errors.append("Charge capacity must be greater than 0.")
        if inputs["charge_ah_reported"] <= 0:
            errors.append("Reported charge capacity must be greater than 0.")
        if inputs["duration_s"] <= 0:
            errors.append("Cycle duration must be greater than 0.")
        if inputs["v_max"] <= inputs["v_min"]:
            errors.append("Maximum voltage must be greater than minimum voltage.")

        if errors:
            for err in errors:
                st.warning(err)
        elif needs_scaler and scaler_missing:
            st.error(
                "Cannot predict: `models/scaler.pkl` is missing. "
                "Export the StandardScaler from your notebook and place it in `models/`."
            )
        else:
            with st.spinner(f"Running {selected_model}…"):
                soh, error = predict(selected_model, inputs)

            if error:
                st.error(f"Prediction error: {error}")
            else:
                section_divider()
                st.markdown("### Prediction result")

                label, description = _soh_interpretation(soh)

                col_result, col_gauge = st.columns([1, 1], gap="large")

                with col_result:
                    # Result box
                    st.markdown(
                        f"""
                        <div class="result-box">
                            <div class="result-label">{selected_model} · Predicted State of Health</div>
                            <div class="result-num">{soh:.2f}<span class="result-unit">%</span></div>
                            <div class="result-interp">{label} — {description}</div>
                            <div class="result-warn">
                                Research estimate only. Not a certified battery safety
                                or warranty assessment.
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    # Input summary
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown("**Input summary**")
                    summary_rows = [
                        {"Feature": FEATURE_LABELS[f], "Value": inputs[f]}
                        for f in FEATURES
                    ]
                    st.dataframe(
                        pd.DataFrame(summary_rows),
                        width="stretch",
                        hide_index=True,
                    )

                with col_gauge:
                    st.plotly_chart(soh_gauge(soh), width="stretch")

                    # Health scale legend
                    st.markdown(
                        """
                        <div style="font-size:.8rem;color:#8ca8c4;line-height:1.9;">
                        <div>🟢 <strong>90–100%</strong> — Excellent</div>
                        <div>🟩 <strong>75–90%</strong> — Good</div>
                        <div>🟡 <strong>60–75%</strong> — Moderate</div>
                        <div>🟠 <strong>40–60%</strong> — Degraded</div>
                        <div>🔴 <strong>0–40%</strong> — Critical</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    section_divider()

    # ── Context and guidance ─────────────────────────────────────────────────
    with st.expander("ℹ️ How to use this tool", expanded=False):
        st.markdown(
            """
            **Model selection**
            - **Random Forest** — best overall performance (lowest MAE, RMSE; highest R²).
              Uses raw, unscaled features.
            - **XGBoost** — second best. Uses raw, unscaled features.
            - **SVR** — good for smooth regression surfaces. Requires the saved StandardScaler.
            - **Linear Regression** — fastest and most interpretable, but lowest accuracy.
              Requires the saved StandardScaler.

            **Feature guidance**
            - `cycle` is the cycle index within a cell's lifetime, not the calendar date.
            - Charge capacities should be close to the nominal 2 Ah; values well above 2 Ah
              may indicate measurement or input errors.
            - `v_max` for a typical LFP/NMC cell is around 4.2 V; `v_min` around 2.5–3.0 V.
            - `duration_s` for a standard 1C charge+discharge cycle is typically 3,000–10,000 s.

            **Interpreting the output**
            - SOH = 100% corresponds to the nominal 2 Ah discharge capacity.
            - The model was trained on cells from Batches 1–5 of the XJTU-2024 dataset.
              Predictions on cells with very different chemistry, temperature, or protocols
              may be less accurate.
            - The prediction interval is not shown; the gauge reflects the point estimate only.
            """
        )

    callout(
        "⚠️ This is a <strong>research prototype</strong>. Predictions are model estimates "
        "based on training data from specific laboratory conditions. Do not use this output "
        "as the basis for safety decisions, warranty claims, or battery replacement actions "
        "without independent verification by qualified engineers.",
        kind="warn",
    )

    app_footer()
