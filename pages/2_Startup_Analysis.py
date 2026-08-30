from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.scoring_engine import calculate_due_diligence_scores


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="StartupIQ | Deep Analysis",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# SESSION STATE
# ============================================================

def initialize_session_state() -> None:
    """Initialize required session state."""

    if "startup_records" not in st.session_state:
        st.session_state.startup_records = []

    if "analysis_history" not in st.session_state:
        st.session_state.analysis_history = []

    if "latest_analysis" not in st.session_state:
        st.session_state.latest_analysis = None


# ============================================================
# SAFE HELPERS
# ============================================================

def safe_float(
    value: Any,
    default: float = 0.0,
) -> float:
    """Safely convert a value to float."""

    try:
        if value is None or value == "":
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def format_currency(
    value: float | int | None,
) -> str:
    """Format currency in INR."""

    if value is None:
        return "Not Available"

    return f"₹{value:,.0f}"


def format_percentage(
    value: float | int | None,
) -> str:
    """Format percentage."""

    if value is None:
        return "Not Available"

    return f"{value:.1f}%"


def format_ratio(
    value: float | int | None,
) -> str:
    """Format ratio."""

    if value is None:
        return "N/A"

    return f"{value:.2f}"


# ============================================================
# SCORE HELPERS
# ============================================================

def score_status(score: float) -> str:
    """Return qualitative score status."""

    if score >= 80:
        return "Excellent"

    if score >= 65:
        return "Strong"

    if score >= 50:
        return "Moderate"

    if score >= 35:
        return "Weak"

    return "Critical"


def display_score_message(
    score: float,
) -> None:
    """Display appropriate Streamlit status."""

    if score >= 80:
        st.success("Excellent investment profile")

    elif score >= 65:
        st.success("Strong investment profile")

    elif score >= 50:
        st.warning("Moderate investment profile")

    elif score >= 35:
        st.warning("Weak investment profile")

    else:
        st.error("Critical investment profile")


# ============================================================
# HEADER
# ============================================================

def display_header(
    startup_record: dict[str, Any],
) -> None:
    """Display analysis header."""

    company = startup_record["company"]

    st.title("🔍 Deep Startup Analysis")

    st.caption(
        "Interactive investment intelligence dashboard"
    )

    st.subheader(
        f"🚀 {company['company_name']}"
    )

    st.write(
        f"**{company['industry']}** · "
        f"{company['startup_stage']} · "
        f"{company['headquarters'] or 'Location not provided'}"
    )

    st.divider()


# ============================================================
# KPI DASHBOARD
# ============================================================

def display_executive_kpis(
    startup_record: dict[str, Any],
    scoring_result: dict[str, Any],
) -> None:
    """Display executive-level KPIs."""

    metrics = startup_record["calculated_metrics"]
    financial = startup_record["financial"]
    customers = startup_record["customers"]

    compliance = scoring_result["compliance_result"]

    overall_score = safe_float(
        scoring_result["overall_score"]
    )

    financial_score = safe_float(
        metrics["financial_health_score"]
    )

    compliance_score = safe_float(
        compliance["compliance_score"]
    )

    runway = metrics["cash_runway_months"]

    if runway is None:
        runway_text = "No Burn"
    else:
        runway_text = f"{runway:.1f} mo"

    st.subheader("📊 Executive Snapshot")

    col1, col2, col3, col4, col5, col6 = st.columns(6)

    with col1:
        st.metric(
            "Overall Score",
            f"{overall_score:.1f}/100",
        )

    with col2:
        st.metric(
            "Risk Level",
            scoring_result["risk_level"],
        )

    with col3:
        st.metric(
            "Financial Health",
            f"{financial_score:.1f}/100",
        )

    with col4:
        st.metric(
            "Compliance",
            f"{compliance_score:.1f}/100",
        )

    with col5:
        st.metric(
            "Cash Runway",
            runway_text,
        )

    with col6:
        st.metric(
            "Customers",
            f"{customers['total_customers']:,}",
        )


# ============================================================
# SCORE GAUGES
# ============================================================

def create_gauge(
    value: float,
    title: str,
) -> go.Figure:
    """Create Plotly gauge."""

    figure = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            title={
                "text": title,
            },
            gauge={
                "axis": {
                    "range": [0, 100],
                },
                "steps": [
                    {
                        "range": [0, 35],
                        "color": "#FEE2E2",
                    },
                    {
                        "range": [35, 50],
                        "color": "#FEF3C7",
                    },
                    {
                        "range": [50, 65],
                        "color": "#FEF9C3",
                    },
                    {
                        "range": [65, 80],
                        "color": "#DBEAFE",
                    },
                    {
                        "range": [80, 100],
                        "color": "#DCFCE7",
                    },
                ],
                "threshold": {
                    "line": {
                        "width": 4,
                    },
                    "thickness": 0.8,
                    "value": value,
                },
            },
        )
    )

    figure.update_layout(
        height=320,
        margin=dict(
            l=30,
            r=30,
            t=60,
            b=20,
        ),
    )

    return figure


def display_score_gauges(
    startup_record: dict[str, Any],
    scoring_result: dict[str, Any],
) -> None:
    """Display score gauges."""

    financial_score = safe_float(
        startup_record["calculated_metrics"][
            "financial_health_score"
        ]
    )

    compliance_score = safe_float(
        scoring_result["compliance_result"][
            "compliance_score"
        ]
    )

    overall_score = safe_float(
        scoring_result["overall_score"]
    )

    st.subheader("🎯 Investment Health")

    col1, col2, col3 = st.columns(3)

    with col1:
        figure = create_gauge(
            overall_score,
            "Overall Due-Diligence Score",
        )

        st.plotly_chart(
            figure,
            width="stretch",
        )

    with col2:
        figure = create_gauge(
            financial_score,
            "Financial Health",
        )

        st.plotly_chart(
            figure,
            width="stretch",
        )

    with col3:
        figure = create_gauge(
            compliance_score,
            "Compliance Readiness",
        )

        st.plotly_chart(
            figure,
            width="stretch",
        )


# ============================================================
# INVESTMENT DECISION
# ============================================================

def display_investment_decision(
    scoring_result: dict[str, Any],
) -> None:
    """Display investment recommendation."""

    score = safe_float(
        scoring_result["overall_score"]
    )

    recommendation = scoring_result[
        "investment_recommendation"
    ]

    st.subheader("💡 Investment Recommendation")

    if score >= 65:
        st.success(
            f"### 🚀 {recommendation}"
        )

    elif score >= 50:
        st.warning(
            f"### ⚠️ {recommendation}"
        )

    else:
        st.error(
            f"### 🛑 {recommendation}"
        )

    display_score_message(score)


# ============================================================
# CATEGORY ANALYSIS
# ============================================================

def display_category_analysis(
    scoring_result: dict[str, Any],
) -> None:
    """Display interactive category analysis."""

    category_scores = scoring_result[
        "category_scores"
    ]

    chart_data = pd.DataFrame(
        {
            "Category": list(
                category_scores.keys()
            ),
            "Score": list(
                category_scores.values()
            ),
        }
    )

    st.subheader("📈 Due-Diligence Category Analysis")

    col1, col2 = st.columns(
        [1, 1]
    )

    with col1:

        figure = px.bar(
            chart_data,
            x="Score",
            y="Category",
            orientation="h",
            text="Score",
            range_x=[0, 100],
            title="Category Performance",
        )

        figure.update_traces(
            texttemplate="%{text:.1f}",
            textposition="outside",
        )

        figure.update_layout(
            height=500,
            xaxis_title="Score / 100",
            yaxis_title="",
        )

        st.plotly_chart(
            figure,
            width="stretch",
        )

    with col2:

        radar = go.Figure()

        radar.add_trace(
            go.Scatterpolar(
                r=list(
                    category_scores.values()
                ),
                theta=list(
                    category_scores.keys()
                ),
                fill="toself",
                name="Startup",
            )
        )

        radar.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                )
            ),
            height=500,
            title="Startup Performance Radar",
        )

        st.plotly_chart(
            radar,
            width="stretch",
        )

    st.dataframe(
        chart_data.sort_values(
            "Score",
            ascending=False,
        ),
        width="stretch",
        hide_index=True,
        column_config={
            "Category": st.column_config.TextColumn(
                "Due-Diligence Area"
            ),
            "Score": st.column_config.ProgressColumn(
                "Score",
                min_value=0,
                max_value=100,
                format="%.1f",
            ),
        },
    )


# ============================================================
# FINANCIAL DASHBOARD
# ============================================================

def display_financial_dashboard(
    startup_record: dict[str, Any],
) -> None:
    """Display financial intelligence dashboard."""

    financial = startup_record["financial"]
    metrics = startup_record["calculated_metrics"]

    st.subheader("💰 Financial Intelligence")

    revenue = safe_float(
        financial["monthly_revenue"]
    )

    expenses = safe_float(
        financial["monthly_expenses"]
    )

    profit_loss = safe_float(
        metrics["profit_loss"]
    )

    burn_rate = safe_float(
        metrics["burn_rate"]
    )

    cash_balance = safe_float(
        financial["cash_balance"]
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Monthly Revenue",
            format_currency(revenue),
        )

    with col2:
        st.metric(
            "Monthly Expenses",
            format_currency(expenses),
        )

    with col3:
        st.metric(
            "Profit / Loss",
            format_currency(profit_loss),
        )

    with col4:
        st.metric(
            "Cash Balance",
            format_currency(cash_balance),
        )

    st.write("")

    chart_data = pd.DataFrame(
        {
            "Metric": [
                "Revenue",
                "Expenses",
                "Cash Balance",
            ],
            "Amount": [
                revenue,
                expenses,
                cash_balance,
            ],
        }
    )

    figure = px.bar(
        chart_data,
        x="Metric",
        y="Amount",
        text="Amount",
        title="Financial Position",
    )

    figure.update_traces(
        texttemplate="₹%{text:,.0f}",
        textposition="outside",
    )

    figure.update_layout(
        height=400,
        yaxis_title="Amount (₹)",
        xaxis_title="",
    )

    st.plotly_chart(
        figure,
        width="stretch",
    )

    ratio_col1, ratio_col2, ratio_col3, ratio_col4 = (
        st.columns(4)
    )

    with ratio_col1:
        st.metric(
            "Profit Margin",
            format_percentage(
                metrics["profit_margin_percentage"]
            ),
        )

    with ratio_col2:
        st.metric(
            "Current Ratio",
            format_ratio(
                metrics["current_ratio"]
            ),
        )

    with ratio_col3:
        st.metric(
            "Debt / Equity",
            format_ratio(
                metrics["debt_to_equity_ratio"]
            ),
        )

    with ratio_col4:
        st.metric(
            "Revenue / Expense",
            format_ratio(
                metrics["revenue_expense_ratio"]
            ),
        )

    runway = metrics[
        "cash_runway_months"
    ]

    if runway is not None:

        st.progress(
            min(
                max(
                    runway / 24,
                    0.0,
                ),
                1.0,
            ),
            text=(
                f"Cash runway: "
                f"{runway:.1f} months"
            ),
        )

    else:

        st.info(
            "The startup currently has no calculated burn rate."
        )


# ============================================================
# CUSTOMER TRACTION
# ============================================================

def display_customer_dashboard(
    startup_record: dict[str, Any],
) -> None:
    """Display customer and traction analytics."""

    customers = startup_record["customers"]
    metrics = startup_record["calculated_metrics"]

    st.subheader("👥 Customer & Traction Intelligence")

    total_customers = safe_float(
        customers["total_customers"]
    )

    new_customers = safe_float(
        customers["new_customers_monthly"]
    )

    lost_customers = safe_float(
        customers["customers_lost_monthly"]
    )

    growth = safe_float(
        customers["customer_growth_rate"]
    )

    retention = safe_float(
        customers["retention_rate"]
    )

    churn = safe_float(
        customers["churn_rate"]
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Customers",
            f"{int(total_customers):,}",
        )

    with col2:
        st.metric(
            "Monthly New",
            f"{int(new_customers):,}",
        )

    with col3:
        st.metric(
            "Customer Growth",
            f"{growth:.1f}%",
        )

    with col4:
        st.metric(
            "Retention",
            f"{retention:.1f}%",
        )

    st.write("")

    traction_data = pd.DataFrame(
        {
            "Metric": [
                "New Customers",
                "Customers Lost",
            ],
            "Customers": [
                new_customers,
                lost_customers,
            ],
        }
    )

    figure = px.bar(
        traction_data,
        x="Metric",
        y="Customers",
        text="Customers",
        title="Monthly Customer Movement",
    )

    figure.update_traces(
        textposition="outside",
    )

    figure.update_layout(
        height=380,
        xaxis_title="",
        yaxis_title="Customers",
    )

    st.plotly_chart(
        figure,
        width="stretch",
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Churn Rate",
            f"{churn:.1f}%",
        )

    with col2:
        st.metric(
            "LTV / CAC",
            format_ratio(
                metrics["ltv_cac_ratio"]
            ),
        )

    with col3:
        st.metric(
            "CAC",
            format_currency(
                customers[
                    "customer_acquisition_cost"
                ]
            ),
        )


# ============================================================
# COMPLIANCE DASHBOARD
# ============================================================

def display_compliance_dashboard(
    scoring_result: dict[str, Any],
) -> None:
    """Display compliance intelligence."""

    compliance = scoring_result[
        "compliance_result"
    ]

    category_scores = compliance[
        "category_scores"
    ]

    maximum_scores = compliance[
        "category_max_scores"
    ]

    st.subheader("🛡️ FinTech Compliance Intelligence")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Compliance Score",
            f"{compliance['compliance_score']}/100",
        )

    with col2:
        st.metric(
            "Risk Level",
            compliance["risk_level"],
        )

    with col3:
        st.metric(
            "Status",
            compliance["compliance_status"],
        )

    chart_rows = []

    for category, score in category_scores.items():

        maximum = safe_float(
            maximum_scores[category]
        )

        percentage = (
            score / maximum * 100
            if maximum > 0
            else 0
        )

        chart_rows.append(
            {
                "Category": category,
                "Score": score,
                "Maximum": maximum,
                "Percentage": percentage,
            }
        )

    chart_data = pd.DataFrame(
        chart_rows
    )

    figure = px.bar(
        chart_data,
        x="Category",
        y="Percentage",
        text="Percentage",
        range_y=[0, 110],
        title="Compliance Readiness by Category",
    )

    figure.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
    )

    figure.update_layout(
        height=450,
        xaxis_title="",
        yaxis_title="Readiness %",
    )

    st.plotly_chart(
        figure,
        width="stretch",
    )

    warning_col, positive_col = st.columns(2)

    with warning_col:

        st.markdown(
            "### ⚠️ Compliance Concerns"
        )

        warnings = compliance[
            "warnings"
        ]

        if warnings:

            for warning in warnings:
                st.warning(warning)

        else:

            st.success(
                "No major compliance concerns identified."
            )

    with positive_col:

        st.markdown(
            "### ✅ Positive Findings"
        )

        findings = compliance[
            "positive_findings"
        ]

        if findings:

            for finding in findings:
                st.success(finding)

        else:

            st.info(
                "No confirmed positive compliance controls."
            )


# ============================================================
# RISK DASHBOARD
# ============================================================

def display_risk_dashboard(
    startup_record: dict[str, Any],
) -> None:
    """Display initial risk indicators."""

    risks = startup_record[
        "initial_risks"
    ]

    st.subheader("⚠️ Risk Intelligence")

    risk_data = pd.DataFrame(
        {
            "Risk Area": [
                "Financial",
                "Market",
                "Technology",
                "Team",
                "Legal",
                "Customer",
            ],
            "Risk Level": [
                risks["financial_risk"],
                risks["market_risk"],
                risks["technology_risk"],
                risks["team_risk"],
                risks["legal_risk"],
                risks["customer_risk"],
            ],
        }
    )

    risk_mapping = {
        "Low": 1,
        "Moderate": 2,
        "High": 3,
        "Information Not Available": 0,
    }

    risk_data["Risk Score"] = (
        risk_data["Risk Level"]
        .map(risk_mapping)
        .fillna(0)
    )

    figure = px.bar(
        risk_data,
        x="Risk Area",
        y="Risk Score",
        color="Risk Level",
        text="Risk Level",
        title="Initial Risk Exposure",
        range_y=[0, 3.5],
    )

    figure.update_layout(
        height=430,
        xaxis_title="",
        yaxis_title="Risk Level",
        yaxis=dict(
            tickvals=[
                0,
                1,
                2,
                3,
            ],
            ticktext=[
                "N/A",
                "Low",
                "Moderate",
                "High",
            ],
        ),
    )

    st.plotly_chart(
        figure,
        width="stretch",
    )

    st.dataframe(
        risk_data[
            [
                "Risk Area",
                "Risk Level",
            ]
        ],
        width="stretch",
        hide_index=True,
    )


# ============================================================
# FINANCIAL WARNINGS
# ============================================================

def display_financial_warnings(
    startup_record: dict[str, Any],
) -> None:
    """Display financial warnings."""

    warnings = startup_record[
        "calculated_metrics"
    ]["financial_warnings"]

    st.subheader("🚨 Financial Concerns")

    if not warnings:

        st.success(
            "No major financial warning was identified."
        )

        return

    for warning in warnings:
        st.warning(warning)


# ============================================================
# METHODOLOGY
# ============================================================

def display_scoring_methodology(
    scoring_result: dict[str, Any],
) -> None:
    """Display scoring methodology."""

    with st.expander(
        "📚 View Scoring Methodology"
    ):

        st.write(
            """
            StartupIQ evaluates multiple dimensions of a startup
            and combines them into a weighted due-diligence score.
            """
        )

        weights = scoring_result[
            "category_weights"
        ]

        rows = []

        for category, weight in weights.items():

            score = safe_float(
                scoring_result[
                    "category_scores"
                ][category]
            )

            rows.append(
                {
                    "Category": category,
                    "Weight": f"{weight * 100:.0f}%",
                    "Score": score,
                    "Contribution": round(
                        score * weight,
                        2,
                    ),
                }
            )

        st.dataframe(
            pd.DataFrame(rows),
            width="stretch",
            hide_index=True,
            column_config={
                "Score": st.column_config.ProgressColumn(
                    "Score",
                    min_value=0,
                    max_value=100,
                    format="%.1f",
                ),
            },
        )

        legal = scoring_result[
            "legal_compliance_breakdown"
        ]

        st.markdown(
            "### Legal & Compliance Breakdown"
        )

        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Component": "General Legal Readiness",
                        "Score": legal[
                            "legal_score"
                        ],
                        "Weight": "35%",
                    },
                    {
                        "Component": (
                            "FinTech Compliance Readiness"
                        ),
                        "Score": legal[
                            "fintech_compliance_score"
                        ],
                        "Weight": "65%",
                    },
                ]
            ),
            width="stretch",
            hide_index=True,
        )


# ============================================================
# COMPLETE RECORD
# ============================================================

def display_complete_record(
    startup_record: dict[str, Any],
) -> None:
    """Display raw startup record."""

    with st.expander(
        "🗂️ View Complete Startup Record"
    ):
        st.json(startup_record)


# ============================================================
# MAIN
# ============================================================

def main() -> None:
    """Run the interactive startup analysis dashboard."""

    initialize_session_state()

    if not st.session_state.startup_records:

        st.title("🔍 Deep Startup Analysis")

        st.warning(
            "No startup has been saved during this session."
        )

        st.info(
            "Go to **Add Startup**, complete the assessment "
            "and save the startup before opening this page."
        )

        st.page_link(
            "pages/1_Add_Startup.py",
            label="➕ Add Startup",
            icon="➕",
        )

        st.stop()

    # --------------------------------------------------------
    # STARTUP SELECTOR
    # --------------------------------------------------------

    startup_names = [
        record["company"]["company_name"]
        for record in st.session_state.startup_records
    ]

    selector_col1, selector_col2 = st.columns(
        [3, 1]
    )

    with selector_col1:

        selected_index = st.selectbox(
            "🔎 Select startup",
            options=range(
                len(startup_names)
            ),
            format_func=lambda index: (
                startup_names[index]
            ),
        )

    startup_record = (
        st.session_state.startup_records[
            selected_index
        ]
    )

    with selector_col2:

        st.write("")
        st.write("")

        if st.button(
            "🔄 Recalculate Analysis",
            width="stretch",
        ):

            st.rerun()

    # --------------------------------------------------------
    # CALCULATE
    # --------------------------------------------------------

    scoring_result = (
        calculate_due_diligence_scores(
            startup_record
        )
    )

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    display_header(
        startup_record
    )

    # --------------------------------------------------------
    # EXECUTIVE KPIs
    # --------------------------------------------------------

    display_executive_kpis(
        startup_record,
        scoring_result,
    )

    st.divider()

    # --------------------------------------------------------
    # MAIN DASHBOARD TABS
    # --------------------------------------------------------

    (
        overview_tab,
        financial_tab,
        traction_tab,
        risk_tab,
        compliance_tab,
    ) = st.tabs(
        [
            "🎯 Executive Overview",
            "💰 Financial Intelligence",
            "👥 Customer Traction",
            "⚠️ Risk Intelligence",
            "🛡️ Compliance",
        ]
    )

    # ========================================================
    # EXECUTIVE OVERVIEW
    # ========================================================

    with overview_tab:

        display_score_gauges(
            startup_record,
            scoring_result,
        )

        st.divider()

        overview_col1, overview_col2 = st.columns(
            [1, 1]
        )

        with overview_col1:

            display_investment_decision(
                scoring_result
            )

        with overview_col2:

            company = startup_record[
                "company"
            ]

            st.markdown(
                "### 🏢 Startup Profile"
            )

            profile_data = {
                "Attribute": [
                    "Industry",
                    "Stage",
                    "Founded",
                    "Employees",
                    "Headquarters",
                    "Registration",
                ],
                "Value": [
                    str(company["industry"]),
                    str(company["startup_stage"]),
                    str(company["founding_date"]),
                    str(company["employee_count"]),
                    str(company["headquarters"]),
                    str(company["registration_status"]),
                ],
            }

            st.dataframe(
                pd.DataFrame(
                    profile_data
                ),
                width="stretch",
                hide_index=True,
            )

        st.divider()

        display_category_analysis(
            scoring_result
        )

    # ========================================================
    # FINANCIAL
    # ========================================================

    with financial_tab:

        display_financial_dashboard(
            startup_record
        )

        st.divider()

        display_financial_warnings(
            startup_record
        )

    # ========================================================
    # CUSTOMER TRACTION
    # ========================================================

    with traction_tab:

        display_customer_dashboard(
            startup_record
        )

    # ========================================================
    # RISK
    # ========================================================

    with risk_tab:

        display_risk_dashboard(
            startup_record
        )

    # ========================================================
    # COMPLIANCE
    # ========================================================

    with compliance_tab:

        display_compliance_dashboard(
            scoring_result
        )

    # --------------------------------------------------------
    # METHODOLOGY
    # --------------------------------------------------------

    st.divider()

    display_scoring_methodology(
        scoring_result
    )

    # --------------------------------------------------------
    # RAW RECORD
    # --------------------------------------------------------

    display_complete_record(
        startup_record
    )

    # --------------------------------------------------------
    # FOOTER
    # --------------------------------------------------------

    st.divider()

    st.caption(
        "StartupIQ · AI-Powered Startup Due Diligence Platform"
    )


if __name__ == "__main__":
    main()