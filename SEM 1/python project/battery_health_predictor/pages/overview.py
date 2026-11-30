"""
Overview page — project introduction, dataset statistics, best model summary.
"""
import streamlit as st
import plotly.graph_objects as go

from utils.config import DATASET_FACTS, BEST_MODEL, MODEL_COLORS, PLOTLY_TEMPLATE
from utils.model_loader import load_metrics, model_status
from utils.ui_helpers import (
    hero_banner,
    metric_row,
    callout,
    section_divider,
    render_model_status_table,
    app_footer,
)
from utils.charts import metric_bars_grouped


def render() -> None:
    hero_banner(
        eyebrow="EV Battery Intelligence · Machine Learning",
        title="Battery Health Predictor",
        body=(
            "A comparative machine-learning study for estimating "
            "<strong>State of Health (SOH)</strong> from cycle-level measurements "
            "using the <strong>XJTU-2024</strong> battery ageing dataset. "
            "Four regression models are evaluated on a battery-wise held-out test split."
        ),
    )

    df = load_metrics()
    best_row = df[df["Model"] == BEST_MODEL].iloc[0]

    # ── Top metric cards ────────────────────────────────────────────────────
    metric_row(
        [
            ("Models evaluated",   str(len(df)),                                    ""),
            ("Dataset",            "XJTU-2024",                                     "47 battery cells"),
            ("Total observations", f"{DATASET_FACTS['observations']:,}",            "8,976 cycle records"),
            ("Train / test split", f"{DATASET_FACTS['train_cells']} / {DATASET_FACTS['test_cells']} cells", "battery-wise, no overlap"),
        ]
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Best model highlight ─────────────────────────────────────────────────
    metric_row(
        [
            ("Best model",    best_row["Model"],                      "lowest RMSE", True),
            ("Best MAE",      f"{best_row['MAE']:.4f} pp",            "percentage points"),
            ("Best RMSE",     f"{best_row['RMSE']:.4f} pp",           "percentage points"),
            ("Best R²",       f"{best_row['R2 Score']:.4f}",          "coefficient of determination"),
        ]
    )

    section_divider()

    # ── Project description ──────────────────────────────────────────────────
    col_left, col_right = st.columns([3, 2], gap="large")

    with col_left:
        st.markdown("### Project overview")
        st.markdown(
            f"""
            This project applies supervised regression to predict **State of Health (SOH)**
            for lithium-ion battery cells undergoing accelerated ageing experiments.

            **SOH calculation**
            ```
            SOH (%) = (Measured discharge capacity / {DATASET_FACTS['nominal_capacity_ah']} Ah) × 100
            ```

            The dataset originates from the **XJTU-2024** battery ageing study, covering
            {DATASET_FACTS['cells']} cells across Batches {DATASET_FACTS['batches']}.
            After filtering for comparable 1C discharge protocols, the working dataset
            contains **{DATASET_FACTS['observations']:,} observations**.

            **Train / test strategy** — cells are assigned exclusively to either the
            training set or the test set (no cycle-level leakage). This mimics a real
            deployment scenario where the model encounters previously unseen battery cells.
            """
        )

        st.markdown("### Input features (6)")
        features_md = """
| Feature | Description |
|---|---|
| `cycle` | Cycle index |
| `charge_ah` | Measured charge capacity (Ah) |
| `charge_ah_reported` | Reported charge capacity from BMS (Ah) |
| `v_max` | Maximum voltage during the cycle (V) |
| `v_min` | Minimum voltage during the cycle (V) |
| `duration_s` | Total cycle duration (seconds) |
        """
        st.markdown(features_md)

    with col_right:
        st.markdown("### Dataset breakdown")
        # Mini donut for train/test cell split
        fig = go.Figure(
            go.Pie(
                labels=["Training cells", "Test cells"],
                values=[
                    DATASET_FACTS["train_cells"],
                    DATASET_FACTS["test_cells"],
                ],
                hole=0.55,
                marker=dict(colors=["#55d3b3", "#6495ed"], line=dict(color="#0d1929", width=2)),
                textfont=dict(size=13, color="#eaf1fa"),
                hovertemplate="<b>%{label}</b><br>%{value} cells (%{percent})<extra></extra>",
            )
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=10, b=0),
            height=220,
            legend=dict(
                font=dict(color="#c8d8ea", size=12),
                bgcolor="rgba(0,0,0,0)",
                orientation="h",
                y=-0.05,
            ),
            annotations=[
                dict(
                    text=f"<b>{DATASET_FACTS['cells']}</b><br>cells",
                    x=0.5, y=0.5,
                    font=dict(size=18, color="#eaf1fa"),
                    showarrow=False,
                )
            ],
        )
        st.plotly_chart(fig, width="stretch")

        st.markdown("### Model performance summary")
        st.dataframe(
            df.sort_values("RMSE").style.format(
                {"MAE": "{:.4f}", "RMSE": "{:.4f}", "R2 Score": "{:.4f}"}
            ).highlight_min(subset=["MAE", "RMSE"], color="#1a3d35")
              .highlight_max(subset=["R2 Score"],    color="#1a3d35"),
            width="stretch",
            hide_index=True,
        )

    section_divider()

    # ── All-metrics grouped bar ──────────────────────────────────────────────
    st.markdown("### All models — metric comparison")
    st.plotly_chart(metric_bars_grouped(df), width="stretch")

    section_divider()

    # ── Artifact status ──────────────────────────────────────────────────────
    with st.expander("📦 Model artifact status", expanded=False):
        status = model_status()
        all_ok = all(v["exists"] for v in status.values())
        if all_ok:
            callout("All model files and the scaler are present.", kind="info")
        else:
            callout(
                "Some artifacts are missing. Live SOH prediction will be limited "
                "until all files are available.",
                kind="warn",
            )
        render_model_status_table(status)

    callout(
        "⚠️ <strong>Research prototype.</strong> Metrics are reproduced from the "
        "project notebook and reflect performance on the held-out battery cells. "
        "This application is not a certified battery diagnostic or safety tool.",
        kind="warn",
    )

    app_footer()
