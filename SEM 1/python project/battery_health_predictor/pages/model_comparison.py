"""
Model Comparison page — interactive metric charts and ranked table.
"""
import streamlit as st
import pandas as pd

from utils.model_loader import load_metrics
from utils.charts import metric_bar, metric_bars_grouped, model_radar
from utils.ui_helpers import (
    hero_banner,
    callout,
    section_divider,
    app_footer,
    badge,
)
from utils.config import BEST_MODEL


def render() -> None:
    hero_banner(
        eyebrow="Model comparison · Regression metrics",
        title="Compare Regression Models",
        body=(
            "Four regression algorithms are benchmarked against the same "
            "<strong>battery-wise held-out test set</strong> (10 cells, 1,574 observations). "
            "Reported metrics are reproduced exactly from the project notebook."
        ),
    )

    df = load_metrics()
    best_row = df[df["Model"] == BEST_MODEL].iloc[0]

    callout(
        f"🏆 <strong>Best model: {BEST_MODEL}</strong> — "
        f"MAE {best_row['MAE']:.4f} pp · "
        f"RMSE {best_row['RMSE']:.4f} pp · "
        f"R² {best_row['R2 Score']:.4f}",
        kind="info",
    )

    section_divider()

    # ── Individual metric tabs ───────────────────────────────────────────────
    st.markdown("### Individual metric breakdown")
    tab_mae, tab_rmse, tab_r2, tab_all = st.tabs(["MAE", "RMSE", "R²", "All metrics"])

    with tab_mae:
        st.caption(
            "**Mean Absolute Error** — average absolute difference between predicted and "
            "actual SOH in percentage points. Lower is better."
        )
        st.plotly_chart(
            metric_bar(df, "MAE", "Mean Absolute Error (pp) — lower is better", ascending=True),
            width="stretch",
        )

    with tab_rmse:
        st.caption(
            "**Root Mean Squared Error** — penalises large errors more than MAE. "
            "Lower is better."
        )
        st.plotly_chart(
            metric_bar(df, "RMSE", "RMSE (pp) — lower is better", ascending=True),
            width="stretch",
        )

    with tab_r2:
        st.caption(
            "**R² (Coefficient of Determination)** — proportion of SOH variance explained "
            "by the model. 1.0 is perfect; higher is better."
        )
        st.plotly_chart(
            metric_bar(df, "R2 Score", "R² Score — higher is better", ascending=False),
            width="stretch",
        )

    with tab_all:
        st.plotly_chart(metric_bars_grouped(df), width="stretch")

    section_divider()

    # ── Radar chart ──────────────────────────────────────────────────────────
    st.markdown("### Normalised model performance")
    st.caption(
        "All three metrics are normalised to [0, 1]. MAE and RMSE are inverted "
        "so that larger area always means better performance."
    )
    st.plotly_chart(model_radar(df), width="stretch")

    section_divider()

    # ── Full ranked table ────────────────────────────────────────────────────
    st.markdown("### Ranked metric table")

    ranked = df.sort_values("RMSE").reset_index(drop=True).copy()
    ranked.insert(0, "Rank", range(1, len(ranked) + 1))
    ranked["Best"] = ranked["Model"].apply(
        lambda m: "🏆 Best" if m == BEST_MODEL else ""
    )

    # Styled table
    styled = (
        ranked.style
        .format({"MAE": "{:.4f}", "RMSE": "{:.4f}", "R2 Score": "{:.4f}"})
        .apply(
            lambda row: [
                "background-color: rgba(85,211,179,0.08); font-weight: 600;"
                if row["Model"] == BEST_MODEL else ""
                for _ in row
            ],
            axis=1,
        )
    )
    st.dataframe(styled, width="stretch", hide_index=True)

    section_divider()

    # ── Interpretation ───────────────────────────────────────────────────────
    st.markdown("### Interpretation")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f"""
            **Why {BEST_MODEL} performs best**

            Random Forest is an ensemble of decision trees, each trained on a
            bootstrap sample of the training data. Averaging many trees reduces
            variance without substantially increasing bias, which makes the model
            well-suited to the non-linear and noisy relationship between cycle-level
            measurements and SOH.

            **MAE vs RMSE**

            RMSE penalises outlier predictions more heavily than MAE because it
            squares the residuals before averaging. Random Forest achieves the
            best score on both, suggesting it predicts extreme SOH values more
            accurately than the other models.
            """
        )
    with col2:
        st.markdown(
            """
            **Why Linear Regression performs worst**

            SOH degradation is not purely linear across all features. Linear
            Regression cannot capture interaction effects or non-linearities
            without manual feature engineering, which explains its higher error
            and lower R².

            **SVR vs XGBoost**

            SVR with an RBF kernel can model local non-linearities but its
            performance depends on careful hyperparameter tuning. XGBoost builds
            trees sequentially, correcting residuals at each step, which gives it
            an edge over SVR in this dataset despite using raw (unscaled) features.
            """
        )

    callout(
        "Metrics reflect a single train/test split fixed at <code>random_state=42</code>. "
        "Results may vary under different random seeds or cross-validation schemes.",
        kind="warn",
    )

    app_footer()
