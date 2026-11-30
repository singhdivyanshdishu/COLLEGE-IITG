"""
Battery Health Predictor — Streamlit entry point.

Run with:
    streamlit run app.py
"""
import streamlit as st

# ── Page config must be the first Streamlit call ─────────────────────────────
st.set_page_config(
    page_title="Battery Health Predictor",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": (
            "**Battery Health Predictor**\n\n"
            "EV Battery Health Prediction Using Machine Learning.\n\n"
            "Dataset: XJTU-2024 · Target: State of Health (SOH)\n\n"
            "Academic research prototype — not a certified safety tool."
        )
    },
)

# ── Inject global CSS ─────────────────────────────────────────────────────────
from utils.config import GLOBAL_CSS  # noqa: E402
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)

# ── Page imports ──────────────────────────────────────────────────────────────
from pages import overview, model_comparison, model_insights, live_prediction, methodology  # noqa: E402

# ── Sidebar navigation ────────────────────────────────────────────────────────
PAGES = {
    "🏠  Overview":           overview,
    "📊  Model Comparison":   model_comparison,
    "🔍  Model Insights":     model_insights,
    "⚡  Live Prediction":    live_prediction,
    "📋  Methodology":        methodology,
}

with st.sidebar:
    st.markdown(
        """
        <div style="padding:1rem 0 .6rem 0;text-align:center;">
            <div style="font-size:2.2rem;">🔋</div>
            <div style="color:#55d3b3;font-size:1.05rem;font-weight:800;
                        letter-spacing:.03em;margin-top:.2rem;">
                Battery Health
            </div>
            <div style="color:#8ca8c4;font-size:.8rem;margin-top:.1rem;">
                Predictor
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div style="height:1px;background:linear-gradient(90deg,transparent,#2a405b,transparent);'
        'margin-bottom:.8rem;"></div>',
        unsafe_allow_html=True,
    )

    selected = st.radio(
        "Navigation",
        list(PAGES.keys()),
        label_visibility="collapsed",
    )

    st.markdown(
        '<div style="height:1px;background:linear-gradient(90deg,transparent,#2a405b,transparent);'
        'margin:1rem 0 .8rem 0;"></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div style="font-size:.78rem;color:#4a6580;line-height:1.9;">
            <div><span style="color:#6ce0c2;font-weight:700;">Dataset</span>
                 &nbsp;XJTU-2024</div>
            <div><span style="color:#6ce0c2;font-weight:700;">Target</span>
                 &nbsp;SOH (%)</div>
            <div><span style="color:#6ce0c2;font-weight:700;">Cells</span>
                 &nbsp;47 (Batches 1–5)</div>
            <div><span style="color:#6ce0c2;font-weight:700;">Best model</span>
                 &nbsp;Random Forest</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div style="margin-top:1.4rem;font-size:.72rem;color:#394f65;
                    font-style:italic;line-height:1.6;">
            Academic research prototype.<br>
            Not a certified safety tool.
        </div>
        """,
        unsafe_allow_html=True,
    )

# ── Render selected page ──────────────────────────────────────────────────────
PAGES[selected].render()
