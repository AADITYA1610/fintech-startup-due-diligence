from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="StartupIQ | Executive Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# STREAMLIT NAVIGATION
# ============================================================
#
# IMPORTANT:
# We use st.navigation instead of the old automatic pages/
# navigation system.
#
# This prevents duplicate navigation items.
#
# Streamlit will use this as the single navigation system.
# ============================================================

dashboard_page = st.Page(
    "app.py",
    title="Executive Dashboard",
    icon="📊",
    default=True,
)

add_startup_page = st.Page(
    "pages/1_Add_Startup.py",
    title="Add Startup",
    icon="➕",
)

analysis_page = st.Page(
    "pages/2_Startup_Analysis.py",
    title="Deep Analysis",
    icon="🔎",
)

assistant_page = st.Page(
    "pages/3_AI_Assistant.py",
    title="AI Assistant",
    icon="🤖",
)

navigation = st.navigation(
    {
        "STARTUP INTELLIGENCE": [
            dashboard_page,
            add_startup_page,
            analysis_page,
            assistant_page,
        ],
    },
    position="sidebar",
    expanded=True,
)


# ============================================================
# SESSION STATE
# ============================================================

def initialize_session_state() -> None:
    """Initialize shared application state."""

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


def get_company_name(
    analysis: dict[str, Any],
) -> str:
    """Extract company name."""

    startup_record = analysis.get(
        "startup_record",
        {},
    )

    company_data = startup_record.get(
        "company",
        {},
    )

    return str(
        company_data.get(
            "company_name",
            company_data.get(
                "name",
                "Unnamed Startup",
            ),
        )
    ).strip() or "Unnamed Startup"


def get_score(
    analysis: dict[str, Any],
) -> float:
    """Extract overall due-diligence score."""

    scoring_result = analysis.get(
        "scoring_result",
        {},
    )

    recommendation_report = analysis.get(
        "recommendation_report",
        {},
    )

    return safe_float(
        recommendation_report.get(
            "due_diligence_score",
            scoring_result.get(
                "overall_score",
                scoring_result.get(
                    "total_score",
                    scoring_result.get(
                        "due_diligence_score",
                        0,
                    ),
                ),
            ),
        )
    )


def get_risk_score(
    analysis: dict[str, Any],
) -> float:
    """Extract overall risk score."""

    risk_report = analysis.get(
        "risk_report",
        {},
    )

    recommendation_report = analysis.get(
        "recommendation_report",
        {},
    )

    return safe_float(
        recommendation_report.get(
            "overall_risk_score",
            risk_report.get(
                "overall_risk_score",
                0,
            ),
        )
    )


def get_risk_level(
    analysis: dict[str, Any],
) -> str:
    """Extract overall risk level."""

    risk_report = analysis.get(
        "risk_report",
        {},
    )

    recommendation_report = analysis.get(
        "recommendation_report",
        {},
    )

    return str(
        recommendation_report.get(
            "overall_risk_level",
            risk_report.get(
                "overall_risk_level",
                "Not Available",
            ),
        )
    ).strip()


def get_investment_decision(
    analysis: dict[str, Any],
) -> str:
    """Extract investment recommendation."""

    recommendation_report = analysis.get(
        "recommendation_report",
        {},
    )

    return str(
        recommendation_report.get(
            "investment_decision",
            "Not Available",
        )
    ).strip()


# ============================================================
# DATA PREPARATION
# ============================================================

def build_history_dataframe() -> pd.DataFrame:
    """Convert analysis history into a dashboard dataframe."""

    history = st.session_state.analysis_history

    rows: list[dict[str, Any]] = []

    for analysis in history:

        rows.append(
            {
                "Startup": get_company_name(
                    analysis
                ),
                "Score": get_score(
                    analysis
                ),
                "Risk Score": get_risk_score(
                    analysis
                ),
                "Risk Level": get_risk_level(
                    analysis
                ),
                "Investment Decision": (
                    get_investment_decision(
                        analysis
                    )
                ),
            }
        )

    return pd.DataFrame(rows)


# ============================================================
# SIDEBAR BRANDING
# ============================================================

def display_sidebar_branding() -> None:
    """
    Add native Streamlit content underneath the navigation.
    
    No HTML/CSS is used here.
    """

    with st.sidebar:

        st.divider()

        st.subheader("🟠 StartupIQ")

        st.caption(
            "AI-Powered Startup Due Diligence"
        )

        st.info(
            """
            **Investment Intelligence**

            Evaluate startup quality, financial
            strength, risk exposure and investment
            readiness.
            """
        )

        st.markdown(
            "### Intelligence Modules"
        )

        st.markdown(
            """
            💰 Financial Health  
            👥 Founders & Team  
            🚀 Product & Technology  
            🌎 Market Opportunity  
            📈 Customers & Traction  
            💵 Funding Position  
            ⚖️ Legal & Compliance  
            🛡️ Risk Assessment  
            🎯 Investment Recommendation
            """
        )

        st.divider()

        st.metric(
            "Session Analyses",
            len(
                st.session_state.analysis_history
            ),
        )

        st.caption(
            "IBM Internship · Group DS12"
        )


# ============================================================
# DASHBOARD HEADER
# ============================================================

def display_header() -> None:
    """Display executive dashboard header."""

    st.title(
        "🟠 StartupIQ"
    )

    st.subheader(
        "Executive Investment Intelligence"
    )

    st.write(
        "A centralized workspace for evaluating startup "
        "financial health, operational strength, market "
        "opportunity, regulatory readiness, risk exposure "
        "and investment potential."
    )

    st.divider()


# ============================================================
# KPI SECTION
# ============================================================

def display_kpi_cards() -> None:
    """Display native Streamlit KPI cards."""

    history = (
        st.session_state.analysis_history
    )

    startup_count = len(history)

    if startup_count == 0:

        average_score = 0.0
        high_risk = 0
        investment_ready = 0

    else:

        scores = [
            get_score(analysis)
            for analysis in history
        ]

        average_score = (
            sum(scores) / len(scores)
            if scores
            else 0.0
        )

        high_risk = sum(
            get_risk_level(analysis)
            in {
                "High",
                "Critical",
            }
            for analysis in history
        )

        investment_ready = sum(
            get_investment_decision(analysis)
            in {
                "Invest",
                "Strong Invest",
                "Recommended",
                "Investment Ready",
            }
            for analysis in history
        )

    st.subheader(
        "📈 Portfolio Snapshot"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        with st.container(
            border=True
        ):

            st.metric(
                label="Startups Evaluated",
                value=startup_count,
                delta=(
                    "Portfolio activity"
                    if startup_count
                    else "No analyses yet"
                ),
            )

    with col2:

        with st.container(
            border=True
        ):

            st.metric(
                label="Portfolio Score",
                value=(
                    f"{average_score:.1f}/100"
                ),
                delta=(
                    "Strong"
                    if average_score >= 75
                    else (
                        "Moderate"
                        if average_score >= 50
                        else "Needs Review"
                    )
                ),
            )

    with col3:

        with st.container(
            border=True
        ):

            st.metric(
                label="High / Critical Risk",
                value=high_risk,
                delta=(
                    "Attention Required"
                    if high_risk > 0
                    else "No major exposure"
                ),
                delta_color="inverse",
            )

    with col4:

        with st.container(
            border=True
        ):

            st.metric(
                label="Investment Ready",
                value=investment_ready,
                delta=(
                    "Positive recommendations"
                    if investment_ready > 0
                    else "Awaiting opportunities"
                ),
            )


# ============================================================
# LATEST ANALYSIS
# ============================================================

def display_latest_analysis() -> None:
    """Display latest startup assessment."""

    analysis = (
        st.session_state.latest_analysis
    )

    st.divider()

    st.subheader(
        "🔎 Latest Investment Assessment"
    )

    if not analysis:

        st.info(
            """
            No startup has been analysed yet.

            Go to **Add Startup** to create your first
            due-diligence assessment.
            """
        )

        return

    company_name = get_company_name(
        analysis
    )

    score = get_score(
        analysis
    )

    risk_score = get_risk_score(
        analysis
    )

    risk_level = get_risk_level(
        analysis
    )

    decision = get_investment_decision(
        analysis
    )

    recommendation = analysis.get(
        "recommendation_report",
        {},
    )

    st.subheader(
        f"🚀 {company_name}"
    )

    metric_col1, metric_col2, metric_col3, metric_col4 = (
        st.columns(4)
    )

    with metric_col1:

        with st.container(
            border=True
        ):

            st.metric(
                "Due-Diligence Score",
                f"{score:.1f}/100",
            )

    with metric_col2:

        with st.container(
            border=True
        ):

            st.metric(
                "Overall Risk Score",
                f"{risk_score:.1f}/100",
            )

    with metric_col3:

        with st.container(
            border=True
        ):

            if risk_level == "Low":

                st.success(
                    f"**Risk Level**\n\n{risk_level}"
                )

            elif risk_level == "Moderate":

                st.warning(
                    f"**Risk Level**\n\n{risk_level}"
                )

            else:

                st.error(
                    f"**Risk Level**\n\n{risk_level}"
                )

    with metric_col4:

        with st.container(
            border=True
        ):

            st.info(
                f"**Investment Decision**\n\n{decision}"
            )

    executive_summary = str(
        recommendation.get(
            "executive_summary",
            "",
        )
    ).strip()

    if executive_summary:

        st.markdown(
            "### Executive Summary"
        )

        st.info(
            executive_summary
        )

    red_flags = recommendation.get(
        "red_flags",
        [],
    )

    recommendations = recommendation.get(
        "top_recommendations",
        [],
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            "### 🚨 Material Risk Flags"
        )

        if not red_flags:

            st.success(
                "No critical or high-severity "
                "red flags identified."
            )

        else:

            for flag in red_flags[:5]:

                severity = str(
                    flag.get(
                        "severity",
                        "High",
                    )
                )

                title = str(
                    flag.get(
                        "title",
                        "Risk identified",
                    )
                )

                category = str(
                    flag.get(
                        "category",
                        "General",
                    )
                )

                if severity.lower() == "critical":

                    st.error(
                        f"**{severity} — {title}**\n\n"
                        f"Category: {category}"
                    )

                else:

                    st.warning(
                        f"**{severity} — {title}**\n\n"
                        f"Category: {category}"
                    )

    with col2:

        st.markdown(
            "### 🎯 Priority Actions"
        )

        if not recommendations:

            st.success(
                "No immediate corrective "
                "actions required."
            )

        else:

            for item in recommendations[:5]:

                priority = str(
                    item.get(
                        "priority",
                        "Medium",
                    )
                )

                title = str(
                    item.get(
                        "title",
                        "Recommended action",
                    )
                )

                action = str(
                    item.get(
                        "action",
                        "",
                    )
                )

                st.info(
                    f"**{priority} — {title}**\n\n"
                    f"{action}"
                )


# ============================================================
# RISK DISTRIBUTION
# ============================================================

def display_risk_distribution(
    data: pd.DataFrame,
) -> None:
    """Display interactive portfolio risk distribution."""

    if data.empty:
        return

    risk_data = (
        data["Risk Level"]
        .value_counts()
        .reset_index()
    )

    risk_data.columns = [
        "Risk Level",
        "Startups",
    ]

    risk_colors = {
        "Low": "#22C55E",
        "Moderate": "#F59E0B",
        "High": "#F97316",
        "Critical": "#DC2626",
        "Not Available": "#94A3B8",
    }

    figure = px.pie(
        risk_data,
        names="Risk Level",
        values="Startups",
        hole=0.60,
        title="Portfolio Risk Distribution",
        color="Risk Level",
        color_discrete_map=risk_colors,
    )

    figure.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Startups: %{value}<br>"
            "Portfolio Share: %{percent}"
            "<extra></extra>"
        ),
    )

    figure.update_layout(
        height=430,
        margin=dict(
            l=20,
            r=20,
            t=70,
            b=20,
        ),
        legend_title_text="Risk Level",
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# ============================================================
# SCORE CHART
# ============================================================

def display_score_chart(
    data: pd.DataFrame,
) -> None:
    """Display startup score comparison."""

    if data.empty:
        return

    figure = px.bar(
        data,
        x="Startup",
        y="Score",
        text="Score",
        title="Startup Due-Diligence Scores",
        color="Score",
        color_continuous_scale=[
            "#FED7AA",
            "#FDBA74",
            "#F97316",
            "#EA580C",
        ],
        hover_data=[
            "Risk Score",
            "Risk Level",
            "Investment Decision",
        ],
    )

    figure.update_traces(
        texttemplate="%{text:.1f}",
        textposition="outside",
    )

    figure.update_layout(
        height=430,
        yaxis=dict(
            range=[0, 110],
            title="Score / 100",
        ),
        xaxis_title="",
        coloraxis_showscale=False,
        margin=dict(
            l=20,
            r=20,
            t=70,
            b=60,
        ),
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# ============================================================
# RISK MATRIX
# ============================================================

def display_risk_matrix(
    data: pd.DataFrame,
) -> None:
    """Display interactive risk vs quality matrix."""

    if data.empty:
        return

    risk_colors = {
        "Low": "#22C55E",
        "Moderate": "#F59E0B",
        "High": "#F97316",
        "Critical": "#DC2626",
        "Not Available": "#94A3B8",
    }

    figure = px.scatter(
        data,
        x="Score",
        y="Risk Score",
        color="Risk Level",
        size="Score",
        hover_name="Startup",
        hover_data=[
            "Investment Decision",
        ],
        color_discrete_map=risk_colors,
        title="Investment Risk vs Startup Quality",
        range_x=[0, 100],
        range_y=[0, 100],
    )

    figure.add_vline(
        x=65,
        line_dash="dash",
        line_color="#F97316",
        annotation_text="Quality Threshold",
    )

    figure.add_hline(
        y=50,
        line_dash="dash",
        line_color="#DC2626",
        annotation_text="Risk Threshold",
    )

    figure.update_traces(
        marker=dict(
            opacity=0.85,
            line=dict(
                width=1,
                color="white",
            ),
        )
    )

    figure.update_layout(
        height=500,
        xaxis_title="Due-Diligence Score",
        yaxis_title="Risk Score",
        margin=dict(
            l=20,
            r=20,
            t=70,
            b=50,
        ),
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# ============================================================
# SCORE DISTRIBUTION
# ============================================================

def display_score_distribution(
    data: pd.DataFrame,
) -> None:
    """Display score distribution."""

    if data.empty:
        return

    figure = px.histogram(
        data,
        x="Score",
        nbins=10,
        title="Portfolio Score Distribution",
        labels={
            "Score": "Due-Diligence Score"
        },
        color_discrete_sequence=[
            "#F97316"
        ],
    )

    figure.update_layout(
        height=400,
        xaxis=dict(
            range=[0, 100],
            title="Score / 100",
        ),
        yaxis_title="Number of Startups",
        bargap=0.08,
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# ============================================================
# STARTUP COMPARISON
# ============================================================

def display_startup_comparison(
    data: pd.DataFrame,
) -> None:
    """Display startup comparison tool."""

    if data.empty:
        return

    st.markdown(
        "### 🔍 Compare Startups"
    )

    selected_startups = st.multiselect(
        "Select startups",
        options=data["Startup"].tolist(),
        default=data["Startup"].tolist(),
    )

    if not selected_startups:

        st.info(
            "Select at least one startup."
        )

        return

    comparison_data = data[
        data["Startup"].isin(
            selected_startups
        )
    ]

    comparison_figure = px.bar(
        comparison_data,
        x="Startup",
        y=[
            "Score",
            "Risk Score",
        ],
        barmode="group",
        title="Quality vs Risk Comparison",
        color_discrete_sequence=[
            "#2563EB",
            "#F97316",
        ],
    )

    comparison_figure.update_layout(
        height=450,
        yaxis=dict(
            range=[0, 100],
            title="Score",
        ),
        xaxis_title="",
    )

    st.plotly_chart(
        comparison_figure,
        use_container_width=True,
    )


# ============================================================
# PORTFOLIO INTELLIGENCE
# ============================================================

def display_portfolio_intelligence() -> None:
    """Display interactive portfolio analytics."""

    history = (
        st.session_state.analysis_history
    )

    if not history:
        return

    data = build_history_dataframe()

    st.divider()

    st.subheader(
        "📊 Portfolio Intelligence"
    )

    st.caption(
        "Interactive analytics across startup quality, "
        "risk exposure and investment attractiveness."
    )

    tab1, tab2, tab3 = st.tabs(
        [
            "🎯 Quality & Risk",
            "📈 Score Analysis",
            "🔍 Startup Comparison",
        ]
    )

    with tab1:

        col1, col2 = st.columns(
            [1, 1]
        )

        with col1:

            with st.container(
                border=True
            ):

                display_risk_distribution(
                    data
                )

        with col2:

            with st.container(
                border=True
            ):

                display_risk_matrix(
                    data
                )

    with tab2:

        with st.container(
            border=True
        ):

            display_score_chart(
                data
            )

        with st.container(
            border=True
        ):

            display_score_distribution(
                data
            )

    with tab3:

        with st.container(
            border=True
        ):

            display_startup_comparison(
                data
            )


# ============================================================
# ANALYSIS HISTORY
# ============================================================

def display_analysis_history() -> None:
    """Display analysis history."""

    history = (
        st.session_state.analysis_history
    )

    st.divider()

    st.subheader(
        "📋 Analysis History"
    )

    if not history:

        st.caption(
            "Completed startup analyses will appear here."
        )

        return

    data = build_history_dataframe()

    display_data = data.copy()

    display_data.insert(
        0,
        "S.No.",
        range(
            1,
            len(display_data) + 1,
        ),
    )

    display_data["Score"] = (
        display_data["Score"]
        .round(2)
    )

    display_data["Risk Score"] = (
        display_data["Risk Score"]
        .round(2)
    )

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True,
        height=350,
        column_config={
            "S.No.": st.column_config.NumberColumn(
                "S.No.",
                width="small",
            ),
            "Startup": st.column_config.TextColumn(
                "Startup",
                width="large",
            ),
            "Score": st.column_config.ProgressColumn(
                "Due-Diligence Score",
                min_value=0,
                max_value=100,
                format="%.1f",
            ),
            "Risk Score": st.column_config.ProgressColumn(
                "Risk Score",
                min_value=0,
                max_value=100,
                format="%.1f",
            ),
        },
    )


# ============================================================
# PLATFORM CAPABILITIES
# ============================================================

def display_platform_capabilities() -> None:
    """Display platform capabilities."""

    st.divider()

    st.subheader(
        "🧠 Due-Diligence Intelligence Modules"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        with st.container(
            border=True
        ):

            st.markdown(
                "### 💰 Financial Health"
            )

            st.write(
                "Revenue, expenses, profitability, burn rate, "
                "cash runway, liquidity, leverage and "
                "financial stability."
            )

            st.success(
                "Financial Engine"
            )

    with col2:

        with st.container(
            border=True
        ):

            st.markdown(
                "### 🛡️ Risk Assessment"
            )

            st.write(
                "Financial, market, legal, technology, "
                "customer, funding and team-related "
                "risk identification."
            )

            st.warning(
                "Risk Engine"
            )

    with col3:

        with st.container(
            border=True
        ):

            st.markdown(
                "### 🎯 Investment Intelligence"
            )

            st.write(
                "Category scores, red flags, priority "
                "actions and investment recommendations."
            )

            st.info(
                "Recommendation Engine"
            )


# ============================================================
# EMPTY STATE
# ============================================================

def display_empty_dashboard() -> None:
    """Display dashboard when no startup exists."""

    st.divider()

    st.subheader(
        "🚀 Start Building Your Investment Portfolio"
    )

    st.info(
        """
        Your executive dashboard will populate automatically
        after completing your first startup assessment.

        Use **Add Startup** from the navigation menu to begin.
        """
    )

    st.markdown(
        "### What you'll get"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.success(
            """
            **📊 Financial Intelligence**

            Evaluate profitability, liquidity,
            runway and financial stability.
            """
        )

    with col2:

        st.warning(
            """
            **⚠️ Risk Intelligence**

            Identify material risks across
            financial, market, legal and
            technology areas.
            """
        )

    with col3:

        st.info(
            """
            **🎯 Investment Intelligence**

            Generate an overall score,
            recommendation and priority actions.
            """
        )


# ============================================================
# FOOTER
# ============================================================

def display_footer() -> None:
    """Display dashboard footer."""

    st.divider()

    st.caption(
        "🟠 StartupIQ · AI-Powered Startup Due Diligence Platform"
    )

    st.caption(
        "IBM Internship Project · Group DS12"
    )


# ============================================================
# DASHBOARD
# ============================================================

def dashboard() -> None:
    """Render the executive dashboard."""

    initialize_session_state()

    display_sidebar_branding()

    display_header()

    display_kpi_cards()

    if not st.session_state.analysis_history:

        display_empty_dashboard()

    else:

        display_latest_analysis()

        display_portfolio_intelligence()

        display_analysis_history()

        display_platform_capabilities()

    display_footer()


# ============================================================
# RUN SELECTED PAGE
# ============================================================

if navigation is dashboard_page:

    dashboard()

else:

    navigation.run()