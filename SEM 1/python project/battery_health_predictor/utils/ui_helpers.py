"""
Reusable Streamlit UI components for the Battery Health Predictor.
"""
import os
import streamlit as st
from utils.config import PLOT_DIR


def hero_banner(eyebrow: str, title: str, body: str) -> None:
    """Render the full-width hero banner."""
    st.markdown(
        f"""
        <div class="hero">
            <div class="eyebrow">{eyebrow}</div>
            <h1>{title}</h1>
            <p>{body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, delta: str = "", highlight: bool = False) -> None:
    """Render a single metric card."""
    cls = "metric-card metric-card-best" if highlight else "metric-card"
    delta_html = f'<div class="metric-delta">{delta}</div>' if delta else ""
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_row(cards: list[tuple]) -> None:
    """
    Render a row of metric cards.

    Parameters
    ----------
    cards : list of (label, value, delta?, highlight?) tuples
    """
    cols = st.columns(len(cards))
    for col, card in zip(cols, cards):
        with col:
            if len(card) == 2:
                metric_card(card[0], card[1])
            elif len(card) == 3:
                metric_card(card[0], card[1], delta=card[2])
            else:
                metric_card(card[0], card[1], delta=card[2], highlight=card[3])


def callout(text: str, kind: str = "info") -> None:
    """Render a styled callout box. kind: 'info' or 'warn'."""
    css_class = "callout-info" if kind == "info" else "callout-warn"
    st.markdown(f'<div class="{css_class}">{text}</div>', unsafe_allow_html=True)


def section_divider() -> None:
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


def show_plot_image(filename: str, caption: str = "", use_container_width: bool = True) -> bool:
    """
    Display a plot PNG from the plots/ folder.

    Returns True if displayed, False if file is missing.
    """
    path = os.path.join(PLOT_DIR, filename)
    if os.path.exists(path):
        width_param = "stretch" if use_container_width else "content"
        st.image(path, caption=caption, width=width_param)
        return True
    return False


def missing_artifact_notice(filename: str, folder: str = "plots") -> None:
    """Show a tidy notice when a plot or file is absent."""
    callout(
        f"📂 <strong>{filename}</strong> is not in the <code>{folder}/</code> folder. "
        "Copy it from your project export to display this content.",
        kind="warn",
    )


def badge(text: str, kind: str = "default") -> str:
    """Return HTML for a small pill badge."""
    cls = "badge-warn" if kind == "warn" else "badge"
    return f'<span class="badge {cls}">{text}</span>'


def render_model_status_table(status: dict) -> None:
    """Display a compact table showing which model/scaler files are present."""
    rows = []
    for name, info in status.items():
        icon = "✅" if info["exists"] else "❌"
        if info["size_mb"] is None:
            size = "—"
        elif info["size_mb"] < 0.01:
            size = f"{info['size_mb'] * 1024:.1f} KB"
        elif info["size_mb"] >= 1.0:
            size = f"{info['size_mb']:.2f} MB"
        else:
            size = f"{info['size_mb'] * 1024:.0f} KB"
        rows.append(
            f"| {icon} | `{info['filename']}` | {size} |"
        )
    table = (
        "| Status | File | Size |\n"
        "|--------|------|------|\n"
        + "\n".join(rows)
    )
    st.markdown(table)


def app_footer() -> None:
    st.markdown(
        """
        <div class="app-footer">
            Battery Health Predictor · EV Battery Health Prediction Using Machine Learning ·
            XJTU-2024 Dataset · Academic research prototype
        </div>
        """,
        unsafe_allow_html=True,
    )
