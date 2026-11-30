"""
Model Insights page — actual vs predicted plots, feature importance, interpretation.
"""
import os
import streamlit as st

from utils.config import PLOT_DIR, MODEL_PLOT_FILES, BEST_MODEL
from utils.model_loader import load_metrics, load_feature_importance
from utils.charts import feature_importance_bar
from utils.ui_helpers import (
    hero_banner,
    callout,
    section_divider,
    show_plot_image,
    missing_artifact_notice,
    app_footer,
)


def render() -> None:
    hero_banner(
        eyebrow="Model insights · Diagnostics",
        title="Model Insights",
        body=(
            "Visual diagnostics for each trained model: scatter plots of actual vs predicted SOH "
            "on the held-out test set, and Random Forest feature importance scores."
        ),
    )

    df = load_metrics()

    # ── Actual vs Predicted — combined overview ──────────────────────────────
    st.markdown("### Actual vs predicted SOH — all models")
    st.caption(
        "Each point is one cycle from the 10 held-out test cells. "
        "The dashed red line is perfect prediction (predicted = actual). "
        "Points closer to this line indicate more accurate predictions."
    )

    combined_shown = show_plot_image("actual_vs_predicted.png")
    if not combined_shown:
        missing_artifact_notice("actual_vs_predicted.png", "plots")

    section_divider()

    # ── Per-model scatter plots ──────────────────────────────────────────────
    st.markdown("### Per-model scatter plots")
    model_order = ["Random Forest", "XGBoost", "SVR", "Linear Regression"]
    tabs = st.tabs(model_order)

    for tab, model_name in zip(tabs, model_order):
        with tab:
            row = df[df["Model"] == model_name]
            if not row.empty:
                r = row.iloc[0]
                col_metrics, col_desc = st.columns([2, 3])
                with col_metrics:
                    st.markdown(
                        f"""
                        | Metric | Value |
                        |--------|-------|
                        | MAE | {r['MAE']:.4f} pp |
                        | RMSE | {r['RMSE']:.4f} pp |
                        | R² | {r['R2 Score']:.4f} |
                        """
                    )
                with col_desc:
                    if model_name == "Random Forest":
                        st.caption(
                            "Random Forest achieves the tightest scatter around the "
                            "diagonal. Points from across the full SOH range (40–100%) "
                            "follow the ideal line closely, with only minor deviations "
                            "at the lower end of the degradation curve."
                        )
                    elif model_name == "XGBoost":
                        st.caption(
                            "XGBoost comes second, with slightly wider scatter than "
                            "Random Forest. It handles the mid-range SOH values well "
                            "but shows marginally more spread near the extremes."
                        )
                    elif model_name == "SVR":
                        st.caption(
                            "SVR (RBF kernel, C=100) produces good predictions in the "
                            "high-SOH region but has more spread at lower SOH levels, "
                            "reflected in its higher RMSE compared to the two tree ensembles."
                        )
                    elif model_name == "Linear Regression":
                        st.caption(
                            "Linear Regression has the widest scatter and the lowest R². "
                            "Its straight decision boundary struggles with the non-linear "
                            "relationship between cycle measurements and SOH degradation."
                        )

            fname = MODEL_PLOT_FILES.get(model_name, "")
            shown = show_plot_image(fname)
            if not shown:
                missing_artifact_notice(fname, "plots")

    section_divider()

    # ── Feature importance ───────────────────────────────────────────────────
    st.markdown("### Random Forest feature importance")
    st.caption(
        "Mean decrease in impurity (Gini importance) across all 300 trees in the "
        "Random Forest. Values sum to 1."
    )

    imp_df = load_feature_importance()
    if imp_df is not None:
        st.plotly_chart(feature_importance_bar(imp_df), width="stretch")

        # Detailed breakdown
        col_chart, col_interp = st.columns([1, 1], gap="large")
        with col_chart:
            st.markdown("**Importance scores**")
            st.dataframe(
                imp_df.style.format({"Importance": "{:.4f}"}),
                width="stretch",
                hide_index=True,
            )
        with col_interp:
            st.markdown("**What does this tell us?**")
            top = imp_df.iloc[0]["Feature"]
            top_score = imp_df.iloc[0]["Importance"]
            st.markdown(
                f"""
                - **`{top}`** is the most influential feature with an importance score
                  of **{top_score:.4f}** (~{top_score*100:.1f}% of total).
                - The two charge capacity features together account for the majority of
                  the model's predictive power, which is unsurprising given that capacity
                  fade is the primary mechanism of battery degradation.
                - **`cycle`** contributes meaningfully, capturing the cumulative ageing effect.
                - Voltage features (**`v_max`**, **`v_min`**) have lower importance here,
                  which may reflect that the dataset's protocol-filtered subset reduces
                  voltage variability.
                """
            )
    else:
        # Fall back to static image
        shown = show_plot_image("feature_importance.png")
        if not shown:
            missing_artifact_notice("feature_importance.png", "plots")
            missing_artifact_notice("feature_importance.csv", "root directory")

    callout(
        "⚠️ <strong>Importance ≠ causation.</strong> Feature importance scores indicate "
        "which variables the fitted Random Forest relies on most to split nodes. They do "
        "not establish that those features <em>cause</em> SOH to change, nor do they reveal "
        "the direction of the relationship. Use SHAP or partial-dependence plots for deeper "
        "causal or directional analysis.",
        kind="warn",
    )

    section_divider()

    # ── Notebook model comparison chart (static) ─────────────────────────────
    with st.expander("📊 Notebook model comparison chart", expanded=False):
        st.caption("Static chart exported directly from the project notebook.")
        shown = show_plot_image("model_comparison.png")
        if not shown:
            missing_artifact_notice("model_comparison.png", "plots")

    app_footer()
