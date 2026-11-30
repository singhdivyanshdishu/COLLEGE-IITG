"""
Methodology page — dataset, SOH calculation, features, split, models,
metrics, and limitations.
"""
import streamlit as st

from utils.config import DATASET_FACTS
from utils.ui_helpers import (
    hero_banner,
    callout,
    section_divider,
    app_footer,
)


def render() -> None:
    hero_banner(
        eyebrow="Methodology · Experimental design",
        title="Methodology",
        body=(
            "A technical overview of the dataset, feature engineering, "
            "train/test split strategy, model choices, and known limitations."
        ),
    )

    # ── Dataset ──────────────────────────────────────────────────────────────
    st.markdown("## 1. Dataset")
    col1, col2 = st.columns([2, 1], gap="large")
    with col1:
        st.markdown(
            f"""
            The **XJTU-2024** battery ageing dataset was collected at Xi'an Jiaotong
            University and covers {DATASET_FACTS['cells']} lithium-ion pouch cells
            (nominal capacity: {DATASET_FACTS['nominal_capacity_ah']} Ah) across six
            experimental batches (Batch-1 to Batch-6).

            Cells were cycled under various charge/discharge protocols until significant
            capacity fade occurred. Each row in the dataset represents one full
            charge–discharge cycle and contains electrical measurements alongside a
            cell identifier and batch label.

            **Raw dataset:** 27,642 rows × 13 columns.
            """
        )
    with col2:
        st.markdown(
            """
            | Property | Value |
            |---|---|
            | Source | XJTU-2024 |
            | Total rows | 27,642 |
            | Columns | 13 |
            | Nominal capacity | 2.0 Ah |
            | Batches | 1–6 |
            | Cells | 55 total |
            """
        )

    section_divider()

    # ── SOH Calculation ──────────────────────────────────────────────────────
    st.markdown("## 2. SOH calculation and dataset filtering")
    st.markdown(
        f"""
        State of Health is defined as the ratio of measured discharge capacity to
        the nominal capacity, expressed as a percentage:

        ```
        SOH (%) = (discharge_ah / {DATASET_FACTS['nominal_capacity_ah']} Ah) × 100
        ```

        **Protocol filtering** — to ensure a fair comparison between cells,
        only observations recorded under comparable 1C discharge protocols are
        retained. This means:

        - **Batches 1–2:** standard 1C discharge cycles (excluding dedicated capacity
          test records).
        - **Batch 3:** "2C charge and 1C discharge" records.
        - **Batch 4:** "2C charge and 1C discharge to 3V" records.
        - **Batch 5:** "1C charge and 1C discharge" capacity test records.
        - **Batch 6:** excluded (different voltage window; not in Batches 1–5).

        After filtering, the **primary modelling dataset** contains
        **{DATASET_FACTS['observations']:,} observations** from
        **{DATASET_FACTS['cells']} cells** in Batches 1–5.
        """
    )

    section_divider()

    # ── Feature selection ────────────────────────────────────────────────────
    st.markdown("## 3. Feature selection")
    st.markdown(
        """
        Six cycle-level measurements are used as predictors. These features were
        chosen because they are routinely available from battery management systems
        and have established physical relationships with capacity fade.

        | Feature | Unit | Rationale |
        |---|---|---|
        | `cycle` | — | Cumulative cycle count captures time-dependent ageing |
        | `charge_ah` | Ah | Measured charge intake; decreases as internal resistance increases |
        | `charge_ah_reported` | Ah | BMS-reported value; discrepancy with measured can signal drift |
        | `v_max` | V | Upper cut-off voltage; small shifts indicate cell state changes |
        | `v_min` | V | Lower cut-off voltage; tracks depth-of-discharge behaviour |
        | `duration_s` | s | Cycle duration; longer cycles at the same C-rate indicate higher resistance |

        No manual polynomial or interaction features were created. Tree-based
        models (XGBoost, Random Forest) can capture non-linear interactions
        automatically; linear models were tested without feature engineering as
        a performance baseline.
        """
    )

    section_divider()

    # ── Train/test split ─────────────────────────────────────────────────────
    st.markdown("## 4. Train / test split")
    col_a, col_b = st.columns([3, 2], gap="large")
    with col_a:
        st.markdown(
            f"""
            Splitting by **battery cell** (rather than by cycle) is critical for
            evaluating generalisation to previously unseen cells — the realistic
            deployment scenario.

            Scikit-learn's `GroupShuffleSplit` with `test_size=0.20` and
            `random_state=42` assigns each cell exclusively to the training or
            test partition:

            - **Training set:** {DATASET_FACTS['train_cells']} cells,
              7,402 observations (83%)
            - **Test set:** {DATASET_FACTS['test_cells']} cells,
              1,574 observations (17%)

            There is **zero overlap** between training and test cells. A cycle-level
            split would allow the model to see earlier cycles from the same cell
            during training and predict its later cycles — inflating test performance
            by exploiting within-cell temporal correlation.
            """
        )
    with col_b:
        st.markdown(
            """
            | Split | Cells | Observations |
            |---|---:|---:|
            | Train | 37 | 7,402 |
            | Test | 10 | 1,574 |
            | **Total** | **47** | **8,976** |
            """
        )
        callout(
            "No cycle from a test cell appeared in training. "
            "This avoids data leakage and measures true out-of-cell generalisation.",
            kind="info",
        )

    section_divider()

    # ── Scaling ──────────────────────────────────────────────────────────────
    st.markdown("## 5. Feature scaling")
    st.markdown(
        """
        **Linear Regression** and **SVR** are sensitive to feature magnitude because
        their learning objective depends on Euclidean distances or dot products in
        feature space. Both models were trained on features standardised with
        `sklearn.preprocessing.StandardScaler` (zero mean, unit variance), fitted
        exclusively on the training set.

        **XGBoost** and **Random Forest** are tree-based and therefore
        invariant to monotone feature transformations. They were trained on
        raw (unscaled) features.

        When making live predictions, the application automatically applies the
        correct preprocessing for each model.
        """
    )

    section_divider()

    # ── Algorithms ───────────────────────────────────────────────────────────
    st.markdown("## 6. Algorithms")

    with st.expander("Linear Regression (baseline)", expanded=False):
        st.markdown(
            """
            Fits a hyperplane through the training data by minimising the sum of
            squared residuals (ordinary least squares). It assumes a linear
            relationship between inputs and SOH — an intentionally simple baseline.

            **Hyperparameters:** default sklearn `LinearRegression` (no regularisation).
            """
        )

    with st.expander("Support Vector Regression (SVR)", expanded=False):
        st.markdown(
            """
            SVR finds a function that fits within an ε-tube around training targets
            while maximising the margin. The RBF (Gaussian) kernel implicitly maps
            inputs to a high-dimensional space, allowing SVR to capture non-linear
            relationships.

            **Hyperparameters:** `kernel='rbf'`, `C=100`, `gamma='scale'`,
            `epsilon=0.1`.
            """
        )

    with st.expander("XGBoost", expanded=False):
        st.markdown(
            """
            Gradient-boosted decision trees trained sequentially, with each tree
            correcting the residuals of the ensemble so far. XGBoost applies
            regularisation terms to the tree structure (L1/L2 on leaf weights,
            maximum depth) to prevent overfitting.

            **Hyperparameters:** `n_estimators=500`, `learning_rate=0.03`,
            `max_depth=5`, `subsample=0.8`, `colsample_bytree=0.8`.
            """
        )

    with st.expander("Random Forest (best model)", expanded=False):
        st.markdown(
            """
            Bagging ensemble of 300 decision trees, each trained on a bootstrap
            sample of the data with a random subset of features considered at each
            split (`max_features='sqrt'`). Averaging over many independently
            constructed trees reduces variance without substantially increasing bias.

            **Hyperparameters:** `n_estimators=300`, `max_depth=15`,
            `min_samples_split=5`, `min_samples_leaf=2`, `max_features='sqrt'`.
            """
        )

    section_divider()

    # ── Evaluation metrics ───────────────────────────────────────────────────
    st.markdown("## 7. Evaluation metrics")
    st.markdown(
        r"""
        All metrics are computed on the held-out test set. Units for MAE and RMSE
        are **percentage points (pp)** of SOH.

        | Metric | Formula | Interpretation |
        |---|---|---|
        | MAE | $\frac{1}{n}\sum|y_i - \hat{y}_i|$ | Average absolute prediction error |
        | RMSE | $\sqrt{\frac{1}{n}\sum(y_i - \hat{y}_i)^2}$ | Error metric that penalises large deviations |
        | R² | $1 - \frac{\sum(y_i - \hat{y}_i)^2}{\sum(y_i - \bar{y})^2}$ | Proportion of SOH variance explained (1.0 = perfect) |
        """
    )

    section_divider()

    # ── Limitations ───────────────────────────────────────────────────────────
    st.markdown("## 8. Limitations")
    callout(
        """
        <ul>
        <li><strong>Single random seed.</strong> The train/test split uses a fixed
        <code>random_state=42</code>. Reported metrics may vary under different seeds
        or k-fold cross-validation.</li>
        <li><strong>Protocol restriction.</strong> Only 1C discharge cycles are
        included. Performance on other protocols (e.g. fast charge, random discharge)
        is unknown.</li>
        <li><strong>Batch scope.</strong> Batches 1–5 only. Cells from Batch 6 are
        excluded; the models are not validated on those conditions.</li>
        <li><strong>No temperature features.</strong> Ambient and cell temperature
        significantly affect degradation; this dataset does not include them.</li>
        <li><strong>No uncertainty quantification.</strong> Point-estimate predictions
        only. Prediction intervals or conformal prediction bands are not implemented.</li>
        <li><strong>Static models.</strong> Models are not retrained or updated online
        as new cycles arrive. Predictions degrade if the new cell's chemistry or
        operating conditions differ substantially from the training data.</li>
        </ul>
        """,
        kind="warn",
    )

    app_footer()
