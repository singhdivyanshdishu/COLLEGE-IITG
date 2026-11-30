"""
Reusable Plotly chart builders for the Battery Health Predictor dashboard.
"""
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

from utils.config import (
    PLOTLY_TEMPLATE,
    MODEL_COLORS,
    BEST_MODEL,
    ACCENT,
    GOLD_COLOR,
)

# ---------------------------------------------------------------------------
# Common layout defaults
# ---------------------------------------------------------------------------

_BASE_LAYOUT = dict(
    template=PLOTLY_TEMPLATE,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(13,25,41,0.55)",
    font=dict(family="Inter, Helvetica Neue, Arial, sans-serif", color="#c8d8ea", size=13),
    margin=dict(l=12, r=12, t=50, b=12),
    hoverlabel=dict(
        bgcolor="#0d1929",
        bordercolor="#2a405b",
        font=dict(color="#eaf1fa", size=13),
    ),
)


def _base_fig(**kwargs) -> go.Figure:
    fig = go.Figure()
    layout = {**_BASE_LAYOUT, **kwargs}
    fig.update_layout(**layout)
    return fig


# ---------------------------------------------------------------------------
# Metric bar charts
# ---------------------------------------------------------------------------

def metric_bar(
    df: pd.DataFrame,
    metric: str,
    title: str,
    ascending: bool = True,
) -> go.Figure:
    """Horizontal bar chart for a single metric (MAE / RMSE / R²)."""
    d = df.sort_values(metric, ascending=ascending).copy()
    colors = [
        GOLD_COLOR if row["Model"] == BEST_MODEL else MODEL_COLORS.get(row["Model"], ACCENT)
        for _, row in d.iterrows()
    ]
    fig = go.Figure(
        go.Bar(
            x=d[metric],
            y=d["Model"],
            orientation="h",
            marker=dict(color=colors, line=dict(color="rgba(0,0,0,0)")),
            text=[f"{v:.4f}" for v in d[metric]],
            textposition="outside",
            textfont=dict(size=12, color="#c8d8ea"),
            hovertemplate="<b>%{y}</b><br>" + metric + ": %{x:.4f}<extra></extra>",
        )
    )
    fig.update_layout(
        **_BASE_LAYOUT,
        title=dict(text=title, font=dict(size=15, color="#eef5ff")),
        xaxis=dict(
            gridcolor="#1c2f43",
            zerolinecolor="#2a405b",
            tickfont=dict(color="#8ca8c4"),
        ),
        yaxis=dict(
            tickfont=dict(color="#c8d8ea", size=13),
            autorange="reversed" if not ascending else True,
        ),
        height=240,
    )
    return fig


def metric_bars_grouped(df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart showing all three metrics side-by-side."""
    metrics = ["MAE", "RMSE", "R2 Score"]
    fig = go.Figure()
    for metric in metrics:
        d = df.copy()
        fig.add_trace(
            go.Bar(
                name=metric,
                x=d["Model"],
                y=d[metric],
                text=[f"{v:.4f}" for v in d[metric]],
                textposition="outside",
                textfont=dict(size=11),
                hovertemplate=f"<b>%{{x}}</b><br>{metric}: %{{y:.4f}}<extra></extra>",
            )
        )
    fig.update_layout(
        **_BASE_LAYOUT,
        title=dict(text="All metrics — lower MAE/RMSE, higher R² is better", font=dict(size=15, color="#eef5ff")),
        barmode="group",
        legend=dict(
            bgcolor="rgba(13,25,41,.7)",
            bordercolor="#2a405b",
            borderwidth=1,
            font=dict(color="#c8d8ea"),
        ),
        xaxis=dict(tickfont=dict(color="#c8d8ea")),
        yaxis=dict(gridcolor="#1c2f43", tickfont=dict(color="#8ca8c4")),
        height=360,
    )
    return fig


# ---------------------------------------------------------------------------
# Radar / spider chart
# ---------------------------------------------------------------------------

def model_radar(df: pd.DataFrame) -> go.Figure:
    """
    Radar chart comparing models on normalised MAE, RMSE, R².
    MAE and RMSE are inverted so that larger = better on all axes.
    """
    d = df.copy()
    # Normalise 0-1, invert error metrics
    for col in ["MAE", "RMSE"]:
        mx, mn = d[col].max(), d[col].min()
        d[col + "_n"] = 1 - (d[col] - mn) / (mx - mn + 1e-9)
    mx, mn = d["R2 Score"].max(), d["R2 Score"].min()
    d["R2_n"] = (d["R2 Score"] - mn) / (mx - mn + 1e-9)

    categories = ["MAE (inverted)", "RMSE (inverted)", "R²"]
    fig = go.Figure()
    for _, row in d.iterrows():
        values = [row["MAE_n"], row["RMSE_n"], row["R2_n"]]
        values_closed = values + [values[0]]
        cats_closed = categories + [categories[0]]
        hex_color = MODEL_COLORS.get(row["Model"], ACCENT)
        # Convert #rrggbb to rgba(r,g,b,0.15) for fill
        r_val = int(hex_color[1:3], 16)
        g_val = int(hex_color[3:5], 16)
        b_val = int(hex_color[5:7], 16)
        fill_color = f"rgba({r_val},{g_val},{b_val},0.15)"
        fig.add_trace(
            go.Scatterpolar(
                r=values_closed,
                theta=cats_closed,
                fill="toself",
                name=row["Model"],
                line=dict(color=hex_color, width=2),
                fillcolor=fill_color,
                hovertemplate=(
                    f"<b>{row['Model']}</b><br>"
                    f"MAE: {row['MAE']:.4f}<br>"
                    f"RMSE: {row['RMSE']:.4f}<br>"
                    f"R²: {row['R2 Score']:.4f}<extra></extra>"
                ),
            )
        )
    fig.update_layout(
        **_BASE_LAYOUT,
        polar=dict(
            bgcolor="rgba(13,25,41,.55)",
            radialaxis=dict(
                visible=True,
                range=[0, 1],
                tickfont=dict(color="#8ca8c4", size=10),
                gridcolor="#2a405b",
                linecolor="#2a405b",
            ),
            angularaxis=dict(
                tickfont=dict(color="#c8d8ea", size=12),
                gridcolor="#2a405b",
                linecolor="#2a405b",
            ),
        ),
        legend=dict(
            bgcolor="rgba(13,25,41,.7)",
            bordercolor="#2a405b",
            borderwidth=1,
            font=dict(color="#c8d8ea"),
        ),
        title=dict(text="Normalised model performance (larger area = better)", font=dict(size=14, color="#eef5ff")),
        height=380,
    )
    return fig


# ---------------------------------------------------------------------------
# Feature importance chart
# ---------------------------------------------------------------------------

def feature_importance_bar(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart for Random Forest feature importance."""
    d = df.sort_values("Importance", ascending=True)
    max_imp = d["Importance"].max()
    colors = [
        GOLD_COLOR if v == max_imp else ACCENT
        for v in d["Importance"]
    ]
    fig = go.Figure(
        go.Bar(
            x=d["Importance"],
            y=d["Feature"],
            orientation="h",
            marker=dict(color=colors),
            text=[f"{v:.4f}" for v in d["Importance"]],
            textposition="outside",
            textfont=dict(size=12, color="#c8d8ea"),
            hovertemplate="<b>%{y}</b><br>Importance: %{x:.4f}<extra></extra>",
        )
    )
    fig.update_layout(
        **_BASE_LAYOUT,
        title=dict(
            text="Random Forest feature importance (mean decrease in impurity)",
            font=dict(size=14, color="#eef5ff"),
        ),
        xaxis=dict(
            title=dict(text="Importance score", font=dict(color="#8ca8c4")),
            gridcolor="#1c2f43",
            zerolinecolor="#2a405b",
            tickfont=dict(color="#8ca8c4"),
        ),
        yaxis=dict(tickfont=dict(color="#c8d8ea", size=13)),
        height=280,
    )
    return fig


# ---------------------------------------------------------------------------
# SOH health gauge
# ---------------------------------------------------------------------------

def soh_gauge(soh: float) -> go.Figure:
    """Plotly indicator gauge for a predicted SOH value."""
    if soh >= 90:
        color = "#55d3b3"
        status = "Excellent"
    elif soh >= 75:
        color = "#6ce0c2"
        status = "Good"
    elif soh >= 60:
        color = "#f5a742"
        status = "Moderate"
    elif soh >= 40:
        color = "#e07b55"
        status = "Degraded"
    else:
        color = "#e05555"
        status = "Critical"

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number+delta",
            value=round(soh, 2),
            number=dict(
                suffix="%",
                font=dict(size=42, color="#f3f7ff"),
            ),
            delta=dict(
                reference=100,
                decreasing=dict(color="#e05555"),
                font=dict(size=14),
            ),
            gauge=dict(
                axis=dict(
                    range=[0, 100],
                    tickwidth=1,
                    tickcolor="#2a405b",
                    tickfont=dict(color="#8ca8c4", size=11),
                    nticks=6,
                ),
                bar=dict(color=color, thickness=0.28),
                bgcolor="rgba(13,25,41,0.6)",
                borderwidth=1,
                bordercolor="#2a405b",
                steps=[
                    dict(range=[0, 40],  color="rgba(224,85,85,0.12)"),
                    dict(range=[40, 60], color="rgba(224,123,85,0.12)"),
                    dict(range=[60, 75], color="rgba(245,167,66,0.12)"),
                    dict(range=[75, 90], color="rgba(108,224,194,0.12)"),
                    dict(range=[90, 100], color="rgba(85,211,179,0.12)"),
                ],
                threshold=dict(
                    line=dict(color=color, width=3),
                    thickness=0.85,
                    value=soh,
                ),
            ),
            title=dict(
                text=f"<b>State of Health</b><br><span style='font-size:0.9em;color:{color}'>{status}</span>",
                font=dict(size=14, color="#c8d8ea"),
            ),
        )
    )
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(13,25,41,0.55)",
        font=dict(family="Inter, Helvetica Neue, Arial, sans-serif", color="#c8d8ea", size=13),
        hoverlabel=dict(
            bgcolor="#0d1929",
            bordercolor="#2a405b",
            font=dict(color="#eaf1fa", size=13),
        ),
        height=320,
        margin=dict(l=30, r=30, t=50, b=20),
    )
    return fig
