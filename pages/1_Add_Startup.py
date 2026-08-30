from __future__ import annotations

from datetime import date
from typing import Any

import streamlit as st

from src.financial_metrics import calculate_all_financial_metrics
from src.recommendations import generate_recommendation_report
from src.risk_analysis import generate_risk_report
from src.scoring_engine import calculate_due_diligence_scores


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Add Startup",
    page_icon="➕",
    layout="wide",
)


# ============================================================
# SESSION STATE
# ============================================================

def initialize_session_state() -> None:
    """
    Initialize shared startup and analysis session data.
    """

    if "startup_records" not in st.session_state:
        st.session_state.startup_records = []

    if "analysis_history" not in st.session_state:
        st.session_state.analysis_history = []

    if "latest_analysis" not in st.session_state:
        st.session_state.latest_analysis = None


# ============================================================
# VALIDATION
# ============================================================

def validate_startup_data(
    company_name: str,
    industry: str,
    founder_count: int,
    monthly_revenue: float,
    monthly_expenses: float,
    cash_balance: float,
) -> list[str]:
    """Validate important startup fields."""

    errors: list[str] = []

    if not company_name.strip():
        errors.append("Company name is required.")

    if not industry.strip():
        errors.append("Industry is required.")

    if founder_count < 1:
        errors.append("A startup must have at least one founder.")

    if monthly_revenue < 0:
        errors.append("Monthly revenue cannot be negative.")

    if monthly_expenses < 0:
        errors.append("Monthly expenses cannot be negative.")

    if cash_balance < 0:
        errors.append("Cash balance cannot be negative.")

    return errors


# ============================================================
# FORMATTING HELPERS
# ============================================================

def format_currency(value: float | int | None) -> str:
    """
    Format a numeric value as Indian rupee currency.
    """

    if value is None:
        return "Not Available"

    return f"₹{value:,.2f}"


def format_ratio(value: float | None) -> str:
    """
    Format a ratio value to two decimal places.
    """

    if value is None:
        return "Not Available"

    return f"{value:.2f}"


def format_percentage(value: float | None) -> str:
    """
    Format a percentage value.
    """

    if value is None:
        return "Not Available"

    return f"{value:.2f}%"


# ============================================================
# FINANCIAL WARNINGS
# ============================================================

def display_financial_warnings(warnings: list[str]) -> None:
    """
    Display financial warnings returned by the analysis engine.
    """

    if not warnings:
        st.success(
            "No major financial warning was identified "
            "from the entered data."
        )
        return

    st.warning(
        f"{len(warnings)} financial concern(s) were identified."
    )

    for warning in warnings:
        st.write(f"• {warning}")


# ============================================================
# SAVED RECORD DISPLAY
# ============================================================

def display_saved_record(record: dict[str, Any]) -> None:
    """
    Display a complete summary of the newly saved startup.
    """

    company = record["company"]
    financial = record["financial"]
    customers = record["customers"]
    metrics = record["calculated_metrics"]

    st.success("Startup information saved successfully.")

    # ---------------------------------------------------------
    # BASIC STARTUP SUMMARY
    # ---------------------------------------------------------

    st.subheader("📋 Saved Startup Summary")

    with st.container(border=True):

        summary_col1, summary_col2, summary_col3, summary_col4 = (
            st.columns(4)
        )

        with summary_col1:
            st.metric(
                label="Company",
                value=company["company_name"],
            )

        with summary_col2:
            st.metric(
                label="Industry",
                value=company["industry"],
            )

        with summary_col3:
            st.metric(
                label="Monthly Revenue",
                value=format_currency(
                    financial["monthly_revenue"]
                ),
            )

        with summary_col4:
            st.metric(
                label="Monthly Profit / Loss",
                value=format_currency(
                    metrics["profit_loss"]
                ),
            )

    st.divider()

    # ---------------------------------------------------------
    # FINANCIAL HEALTH
    # ---------------------------------------------------------

    st.subheader("💰 Financial Health Assessment")

    with st.container(border=True):

        health_col1, health_col2, health_col3, health_col4 = (
            st.columns(4)
        )

        with health_col1:
            st.metric(
                label="Financial Health Score",
                value=f"{metrics['financial_health_score']}/100",
            )

        with health_col2:
            st.metric(
                label="Financial Health",
                value=metrics["financial_health_label"],
            )

        with health_col3:
            st.metric(
                label="Monthly Burn Rate",
                value=format_currency(
                    metrics["burn_rate"]
                ),
            )

        with health_col4:
            runway = metrics["cash_runway_months"]

            if runway is None:
                runway_text = "No Current Burn"
            else:
                runway_text = f"{runway:.1f} months"

            st.metric(
                label="Cash Runway",
                value=runway_text,
            )

    # ---------------------------------------------------------
    # FINANCIAL RATIOS
    # ---------------------------------------------------------

    st.markdown("#### Important Financial Ratios")

    with st.container(border=True):

        ratio_col1, ratio_col2, ratio_col3, ratio_col4 = (
            st.columns(4)
        )

        with ratio_col1:
            st.metric(
                label="Profit Margin",
                value=format_percentage(
                    metrics["profit_margin_percentage"]
                ),
                help=(
                    "Profit or loss expressed as a percentage "
                    "of monthly revenue."
                ),
            )

        with ratio_col2:
            st.metric(
                label="Current Ratio",
                value=format_ratio(
                    metrics["current_ratio"]
                ),
                help=(
                    "Current assets divided by current liabilities."
                ),
            )

        with ratio_col3:
            st.metric(
                label="Debt-to-Equity",
                value=format_ratio(
                    metrics["debt_to_equity_ratio"]
                ),
                help=(
                    "Total debt divided by total equity."
                ),
            )

        with ratio_col4:
            st.metric(
                label="Revenue / Expense Ratio",
                value=format_ratio(
                    metrics["revenue_expense_ratio"]
                ),
                help=(
                    "Monthly revenue divided by monthly expenses."
                ),
            )

        customer_ratio_col1, customer_ratio_col2 = st.columns(2)

        with customer_ratio_col1:
            st.metric(
                label="LTV-to-CAC Ratio",
                value=format_ratio(
                    metrics["ltv_cac_ratio"]
                ),
                help=(
                    "Customer lifetime value divided by "
                    "customer acquisition cost."
                ),
            )

        with customer_ratio_col2:
            st.metric(
                label="Customer Churn Rate",
                value=format_percentage(
                    customers["churn_rate"]
                ),
                help=(
                    "Percentage of customers lost during "
                    "the measurement period."
                ),
            )

    # ---------------------------------------------------------
    # WARNINGS
    # ---------------------------------------------------------

    st.markdown("#### ⚠️ Financial Concerns")

    with st.container(border=True):
        display_financial_warnings(
            metrics["financial_warnings"]
        )

    # ---------------------------------------------------------
    # COMPLETE INFORMATION
    # ---------------------------------------------------------

    with st.expander(
        "🔎 View complete saved startup information"
    ):
        st.json(record)


# ============================================================
# MAIN PAGE
# ============================================================

def main() -> None:
    """Run the startup data-entry page."""

    initialize_session_state()

    # ========================================================
    # PAGE HEADER
    # ========================================================

    st.title("➕ Add Startup")

    st.caption(
        "Build a complete startup profile for financial, "
        "operational, regulatory and investment analysis."
    )

    st.info(
        "Fields marked with * are important for the initial "
        "assessment. Enter the most accurate information currently "
        "available."
    )

    # ========================================================
    # FORM
    # ========================================================

    with st.form("startup_due_diligence_form"):

        # ====================================================
        # NAVIGATION TABS
        # ====================================================

        (
            company_tab,
            team_tab,
            product_tab,
            market_tab,
            financial_tab,
            customer_tab,
            funding_tab,
            legal_tab,
            compliance_tab,
        ) = st.tabs(
            [
                "🏢 Company",
                "👥 Founders & Team",
                "🚀 Product",
                "🌍 Market",
                "💰 Financial",
                "👤 Customers",
                "💵 Funding",
                "⚖️ Legal & Risks",
                "🛡️ Compliance",
            ]
        )

        # ====================================================
        # COMPANY
        # ====================================================

        with company_tab:

            st.subheader("🏢 Company Information")

            st.caption(
                "Provide the startup's basic identity, registration "
                "and operating information."
            )

            with st.container(border=True):

                company_col1, company_col2 = st.columns(2)

                with company_col1:

                    company_name = st.text_input(
                        "Company name *",
                        placeholder="Example: FinTrack Technologies",
                    )

                    registration_number = st.text_input(
                        "Registration number",
                        placeholder="Example: U72900XX2022PTC123456",
                    )

                    founding_date = st.date_input(
                        "Founding date",
                        value=date(2022, 1, 1),
                        max_value=date.today(),
                    )

                    headquarters = st.text_input(
                        "Headquarters",
                        placeholder="Example: Bengaluru, India",
                    )

                with company_col2:

                    industry = st.text_input(
                        "Industry *",
                        placeholder="Example: FinTech",
                    )

                    startup_stage = st.selectbox(
                        "Startup stage",
                        [
                            "Idea Stage",
                            "Pre-Seed",
                            "Seed",
                            "Series A",
                            "Series B",
                            "Series C or Later",
                            "Growth Stage",
                        ],
                    )

                    registration_status = st.selectbox(
                        "Registration status",
                        [
                            "Registered",
                            "Registration in Progress",
                            "Not Registered",
                            "Information Not Available",
                        ],
                    )

                    employee_count = st.number_input(
                        "Number of employees",
                        min_value=0,
                        value=1,
                        step=1,
                    )

                website = st.text_input(
                    "Company website",
                    placeholder="https://example.com",
                )

                company_description = st.text_area(
                    "Company description",
                    placeholder=(
                        "Briefly explain what the startup does and "
                        "which customers it serves."
                    ),
                    height=120,
                )

        # ====================================================
        # FOUNDERS & TEAM
        # ====================================================

        with team_tab:

            st.subheader("👥 Founders and Team")

            st.caption(
                "Evaluate founder experience, team capabilities "
                "and key-person dependency."
            )

            with st.container(border=True):

                team_col1, team_col2 = st.columns(2)

                with team_col1:

                    founder_count = st.number_input(
                        "Number of founders *",
                        min_value=1,
                        value=1,
                        step=1,
                    )

                    founder_experience_years = st.number_input(
                        "Average founder experience in years",
                        min_value=0.0,
                        value=0.0,
                        step=0.5,
                    )

                    previous_startup_experience = st.selectbox(
                        "Previous startup experience",
                        [
                            "Yes",
                            "No",
                            "Partially",
                            "Information Not Available",
                        ],
                    )

                    industry_experience = st.number_input(
                        "Average industry experience in years",
                        min_value=0.0,
                        value=0.0,
                        step=0.5,
                    )

                with team_col2:

                    technical_team_strength = st.slider(
                        "Technical team strength",
                        min_value=1,
                        max_value=10,
                        value=5,
                        help="1 = very weak, 10 = very strong.",
                    )

                    business_team_strength = st.slider(
                        "Business team strength",
                        min_value=1,
                        max_value=10,
                        value=5,
                    )

                    team_stability = st.slider(
                        "Team stability",
                        min_value=1,
                        max_value=10,
                        value=5,
                    )

                    key_person_dependency = st.selectbox(
                        "Key-person dependency risk",
                        [
                            "Low",
                            "Moderate",
                            "High",
                            "Information Not Available",
                        ],
                    )

                founder_details = st.text_area(
                    "Founder and key team details",
                    placeholder=(
                        "Mention founder names, education, experience, "
                        "roles and relevant achievements."
                    ),
                    height=150,
                )

        # ====================================================
        # PRODUCT
        # ====================================================

        with product_tab:

            st.subheader("🚀 Product or Service")

            st.caption(
                "Assess the product's maturity, uniqueness, "
                "technology readiness and scalability."
            )

            with st.container(border=True):

                product_name = st.text_input(
                    "Product or service name",
                    placeholder="Example: FinTrack Expense Manager",
                )

                problem_statement = st.text_area(
                    "What problem does the product solve?",
                    placeholder="Describe the customer problem clearly.",
                    height=120,
                )

                product_description = st.text_area(
                    "Product or service description",
                    placeholder=(
                        "Explain how the product solves the problem."
                    ),
                    height=120,
                )

                product_col1, product_col2 = st.columns(2)

                with product_col1:

                    product_stage = st.selectbox(
                        "Product stage",
                        [
                            "Concept Only",
                            "Prototype",
                            "Minimum Viable Product",
                            "Early Customers",
                            "Market Ready",
                            "Scaling",
                        ],
                    )

                    working_mvp = st.selectbox(
                        "Is a working MVP available?",
                        [
                            "Yes",
                            "No",
                            "Under Development",
                            "Information Not Available",
                        ],
                    )

                    intellectual_property = st.selectbox(
                        "Intellectual property status",
                        [
                            "Patent Granted",
                            "Patent Filed",
                            "Trademark Registered",
                            "Internally Developed Technology",
                            "No Intellectual Property",
                            "Information Not Available",
                        ],
                    )

                with product_col2:

                    product_uniqueness = st.slider(
                        "Product uniqueness",
                        min_value=1,
                        max_value=10,
                        value=5,
                    )

                    technology_readiness = st.slider(
                        "Technology readiness",
                        min_value=1,
                        max_value=10,
                        value=5,
                    )

                    product_scalability = st.slider(
                        "Product scalability",
                        min_value=1,
                        max_value=10,
                        value=5,
                    )

                unique_selling_proposition = st.text_area(
                    "Unique selling proposition",
                    placeholder=(
                        "Explain what makes the product different "
                        "from competing solutions."
                    ),
                    height=100,
                )

        # ====================================================
        # MARKET
        # ====================================================

        with market_tab:

            st.subheader("🌍 Market Opportunity")

            st.caption(
                "Understand the target market, growth potential "
                "and competitive landscape."
            )

            with st.container(border=True):

                target_customers = st.text_area(
                    "Target customers",
                    placeholder=(
                        "Example: Small and medium-sized Indian "
                        "businesses with 10–100 employees."
                    ),
                    height=100,
                )

                market_col1, market_col2 = st.columns(2)

                with market_col1:

                    total_addressable_market = st.number_input(
                        "Total addressable market in ₹",
                        min_value=0.0,
                        value=0.0,
                        step=100000.0,
                    )

                    serviceable_available_market = st.number_input(
                        "Serviceable available market in ₹",
                        min_value=0.0,
                        value=0.0,
                        step=100000.0,
                    )

                    market_growth_rate = st.number_input(
                        "Estimated annual market growth rate (%)",
                        min_value=-100.0,
                        max_value=1000.0,
                        value=0.0,
                        step=1.0,
                    )

                with market_col2:

                    competitor_count = st.number_input(
                        "Number of major competitors",
                        min_value=0,
                        value=0,
                        step=1,
                    )

                    competition_level = st.selectbox(
                        "Competition level",
                        [
                            "Low",
                            "Moderate",
                            "High",
                            "Very High",
                            "Information Not Available",
                        ],
                    )

                    competitive_advantage_strength = st.slider(
                        "Competitive advantage strength",
                        min_value=1,
                        max_value=10,
                        value=5,
                    )

                competitor_details = st.text_area(
                    "Major competitors",
                    placeholder=(
                        "Mention competitor names and important differences."
                    ),
                    height=120,
                )

        # ====================================================
        # FINANCIAL
        # ====================================================

        with financial_tab:

            st.subheader("💰 Financial Health")

            st.caption(
                "Enter monthly figures wherever applicable."
            )

            with st.container(border=True):

                financial_col1, financial_col2 = st.columns(2)

                with financial_col1:

                    monthly_revenue = st.number_input(
                        "Monthly revenue in ₹ *",
                        min_value=0.0,
                        value=0.0,
                        step=10000.0,
                    )

                    monthly_expenses = st.number_input(
                        "Monthly expenses in ₹ *",
                        min_value=0.0,
                        value=0.0,
                        step=10000.0,
                    )

                    cash_balance = st.number_input(
                        "Available cash balance in ₹ *",
                        min_value=0.0,
                        value=0.0,
                        step=10000.0,
                    )

                    gross_profit = st.number_input(
                        "Monthly gross profit in ₹",
                        value=0.0,
                        step=10000.0,
                    )

                with financial_col2:

                    current_assets = st.number_input(
                        "Current assets in ₹",
                        min_value=0.0,
                        value=0.0,
                        step=10000.0,
                    )

                    current_liabilities = st.number_input(
                        "Current liabilities in ₹",
                        min_value=0.0,
                        value=0.0,
                        step=10000.0,
                    )

                    total_debt = st.number_input(
                        "Total debt in ₹",
                        min_value=0.0,
                        value=0.0,
                        step=10000.0,
                    )

                    total_equity = st.number_input(
                        "Total equity in ₹",
                        min_value=0.0,
                        value=0.0,
                        step=10000.0,
                    )

                revenue_growth_rate = st.number_input(
                    "Revenue growth rate (%)",
                    min_value=-100.0,
                    max_value=1000.0,
                    value=0.0,
                    step=1.0,
                )

                financial_records_available = st.selectbox(
                    "Financial records available for verification?",
                    [
                        "Audited Records Available",
                        "Unaudited Records Available",
                        "Partial Records Available",
                        "No Records Available",
                    ],
                )

        # ====================================================
        # CUSTOMERS
        # ====================================================

        with customer_tab:

            st.subheader("👤 Customers and Growth")

            st.caption(
                "Measure customer acquisition, retention, churn "
                "and unit economics."
            )

            with st.container(border=True):

                customer_col1, customer_col2 = st.columns(2)

                with customer_col1:

                    total_customers = st.number_input(
                        "Total customers",
                        min_value=0,
                        value=0,
                        step=1,
                    )

                    new_customers_monthly = st.number_input(
                        "New customers acquired per month",
                        min_value=0,
                        value=0,
                        step=1,
                    )

                    customers_lost_monthly = st.number_input(
                        "Customers lost per month",
                        min_value=0,
                        value=0,
                        step=1,
                    )

                    customer_growth_rate = st.number_input(
                        "Customer growth rate (%)",
                        min_value=-100.0,
                        max_value=1000.0,
                        value=0.0,
                        step=1.0,
                    )

                with customer_col2:

                    retention_rate = st.number_input(
                        "Customer retention rate (%)",
                        min_value=0.0,
                        max_value=100.0,
                        value=0.0,
                        step=1.0,
                    )

                    churn_rate = st.number_input(
                        "Customer churn rate (%)",
                        min_value=0.0,
                        max_value=100.0,
                        value=0.0,
                        step=1.0,
                    )

                    customer_acquisition_cost = st.number_input(
                        "Customer acquisition cost in ₹",
                        min_value=0.0,
                        value=0.0,
                        step=100.0,
                    )

                    customer_lifetime_value = st.number_input(
                        "Customer lifetime value in ₹",
                        min_value=0.0,
                        value=0.0,
                        step=100.0,
                    )

                major_customer_dependency = st.selectbox(
                    "Dependency on major customers",
                    [
                        "Low",
                        "Moderate",
                        "High",
                        "Information Not Available",
                    ],
                )

        # ====================================================
        # FUNDING
        # ====================================================

        with funding_tab:

            st.subheader("💵 Funding")

            st.caption(
                "Capture previous funding, current valuation, "
                "funding requirements and planned capital use."
            )

            with st.container(border=True):

                funding_col1, funding_col2 = st.columns(2)

                with funding_col1:

                    previous_funding = st.number_input(
                        "Total previous funding received in ₹",
                        min_value=0.0,
                        value=0.0,
                        step=100000.0,
                    )

                    number_of_funding_rounds = st.number_input(
                        "Number of previous funding rounds",
                        min_value=0,
                        value=0,
                        step=1,
                    )

                    current_valuation = st.number_input(
                        "Current startup valuation in ₹",
                        min_value=0.0,
                        value=0.0,
                        step=100000.0,
                    )

                with funding_col2:

                    funding_sought = st.number_input(
                        "Funding currently sought in ₹",
                        min_value=0.0,
                        value=0.0,
                        step=100000.0,
                    )

                    equity_offered = st.number_input(
                        "Equity offered (%)",
                        min_value=0.0,
                        max_value=100.0,
                        value=0.0,
                        step=0.5,
                    )

                    investor_count = st.number_input(
                        "Number of existing investors",
                        min_value=0,
                        value=0,
                        step=1,
                    )

                investor_details = st.text_area(
                    "Previous or existing investor details",
                    placeholder=(
                        "Mention investor names and funding rounds."
                    ),
                    height=100,
                )

                use_of_funds = st.text_area(
                    "Planned use of new funding",
                    placeholder=(
                        "Example: Product development, recruitment, "
                        "marketing and geographical expansion."
                    ),
                    height=120,
                )

        # ====================================================
        # LEGAL & RISKS
        # ====================================================

        with legal_tab:

            st.subheader("⚖️ Legal, Compliance and Risks")

            st.caption(
                "Identify legal obligations, regulatory issues "
                "and initial risk indicators."
            )

            with st.container(border=True):

                legal_col1, legal_col2 = st.columns(2)

                with legal_col1:

                    required_licenses_available = st.selectbox(
                        "Are all required licences available?",
                        [
                            "Yes",
                            "No",
                            "Partially",
                            "Not Applicable",
                            "Information Not Available",
                        ],
                    )

                    tax_compliance = st.selectbox(
                        "Tax compliance status",
                        [
                            "Compliant",
                            "Partially Compliant",
                            "Non-Compliant",
                            "Information Not Available",
                        ],
                    )

                    founder_agreement = st.selectbox(
                        "Is a founder agreement available?",
                        [
                            "Yes",
                            "No",
                            "Information Not Available",
                        ],
                    )

                    employee_agreements = st.selectbox(
                        "Are employee agreements available?",
                        [
                            "Yes",
                            "No",
                            "Partially",
                            "Information Not Available",
                        ],
                    )

                with legal_col2:

                    pending_lawsuits = st.selectbox(
                        "Are there any pending lawsuits?",
                        [
                            "No",
                            "Yes",
                            "Information Not Available",
                        ],
                    )

                    regulatory_issues = st.selectbox(
                        "Are there any regulatory issues?",
                        [
                            "No",
                            "Yes",
                            "Information Not Available",
                        ],
                    )

                    privacy_policy_available = st.selectbox(
                        "Is a data privacy policy available?",
                        [
                            "Yes",
                            "No",
                            "Not Applicable",
                            "Information Not Available",
                        ],
                    )

                    data_security_measures = st.selectbox(
                        "Data security measures",
                        [
                            "Strong",
                            "Adequate",
                            "Weak",
                            "Not Applicable",
                            "Information Not Available",
                        ],
                    )

                legal_issue_details = st.text_area(
                    "Legal or compliance issue details",
                    placeholder=(
                        "Describe lawsuits, regulatory concerns, "
                        "licence issues or unresolved obligations."
                    ),
                    height=120,
                )

                st.markdown("#### Initial Risk Indicators")

                risk_col1, risk_col2 = st.columns(2)

                with risk_col1:

                    financial_risk_indicator = st.selectbox(
                        "Financial risk",
                        [
                            "Low",
                            "Moderate",
                            "High",
                            "Information Not Available",
                        ],
                    )

                    market_risk_indicator = st.selectbox(
                        "Market risk",
                        [
                            "Low",
                            "Moderate",
                            "High",
                            "Information Not Available",
                        ],
                    )

                    technology_risk_indicator = st.selectbox(
                        "Technology risk",
                        [
                            "Low",
                            "Moderate",
                            "High",
                            "Information Not Available",
                        ],
                    )

                with risk_col2:

                    team_risk_indicator = st.selectbox(
                        "Team dependency risk",
                        [
                            "Low",
                            "Moderate",
                            "High",
                            "Information Not Available",
                        ],
                    )

                    legal_risk_indicator = st.selectbox(
                        "Legal risk",
                        [
                            "Low",
                            "Moderate",
                            "High",
                            "Information Not Available",
                        ],
                    )

                    customer_risk_indicator = st.selectbox(
                        "Customer risk",
                        [
                            "Low",
                            "Moderate",
                            "High",
                            "Information Not Available",
                        ],
                    )

        # ====================================================
        # COMPLIANCE
        # ====================================================

        with compliance_tab:

            st.subheader("🛡️ Regulatory and Compliance Details")

            st.caption(
                "Provide information about regulatory readiness, "
                "KYC, AML, security, fraud prevention and privacy."
            )

            # ------------------------------------------------
            # REGULATORY READINESS
            # ------------------------------------------------

            st.markdown("#### Regulatory Readiness")

            with st.container(border=True):

                regulatory_col1, regulatory_col2 = st.columns(2)

                with regulatory_col1:

                    regulator_identified = st.checkbox(
                        "Applicable financial regulator identified"
                    )

                    regulatory_registration = st.checkbox(
                        "Regulatory registration completed"
                    )

                with regulatory_col2:

                    required_licenses = st.checkbox(
                        "Required licences are available"
                    )

                    regulatory_penalties = st.number_input(
                        "Number of regulatory penalties",
                        min_value=0,
                        value=0,
                        step=1,
                    )

            # ------------------------------------------------
            # KYC & AML
            # ------------------------------------------------

            st.markdown("#### KYC and AML")

            with st.container(border=True):

                kyc_col1, kyc_col2 = st.columns(2)

                with kyc_col1:

                    kyc_implemented = st.checkbox(
                        "KYC process implemented"
                    )

                    aml_implemented = st.checkbox(
                        "AML controls implemented"
                    )

                with kyc_col2:

                    transaction_monitoring = st.checkbox(
                        "Transaction monitoring available"
                    )

                    suspicious_activity_process = st.checkbox(
                        "Suspicious activity review process available"
                    )

            # ------------------------------------------------
            # DATA SECURITY
            # ------------------------------------------------

            st.markdown("#### Data Security")

            with st.container(border=True):

                security_col1, security_col2 = st.columns(2)

                with security_col1:

                    data_encryption = st.checkbox(
                        "Sensitive data is encrypted"
                    )

                    security_audit = st.checkbox(
                        "Security audit completed"
                    )

                    pci_dss_compliant = st.checkbox(
                        "PCI-DSS compliance available"
                    )

                with security_col2:

                    access_controls = st.checkbox(
                        "Role-based access controls implemented"
                    )

                    incident_response_plan = st.checkbox(
                        "Security incident response plan available"
                    )

            # ------------------------------------------------
            # FRAUD PREVENTION
            # ------------------------------------------------

            st.markdown("#### Fraud Prevention")

            with st.container(border=True):

                fraud_col1, fraud_col2 = st.columns(2)

                with fraud_col1:

                    fraud_detection = st.checkbox(
                        "Fraud-detection system implemented"
                    )

                    fraud_team = st.checkbox(
                        "Dedicated fraud or risk team"
                    )

                with fraud_col2:

                    fraud_incidents = st.number_input(
                        "Number of reported fraud incidents",
                        min_value=0,
                        value=0,
                        step=1,
                    )

            # ------------------------------------------------
            # PRIVACY
            # ------------------------------------------------

            st.markdown("#### Privacy")

            with st.container(border=True):

                privacy_col1, privacy_col2 = st.columns(2)

                with privacy_col1:

                    privacy_policy = st.checkbox(
                        "Privacy policy available"
                    )

                    customer_consent = st.checkbox(
                        "Customer consent is collected"
                    )

                with privacy_col2:

                    data_retention_policy = st.checkbox(
                        "Data-retention policy available"
                    )

                    data_breaches = st.number_input(
                        "Number of historical data breaches",
                        min_value=0,
                        value=0,
                        step=1,
                    )

        # ====================================================
        # SUBMIT
        # ====================================================

        st.divider()

        st.caption(
            "Review the information across all sections before "
            "starting the automated due-diligence analysis."
        )

        submit_button = st.form_submit_button(
            "🚀 Save Startup & Run Due-Diligence Analysis",
            type="primary",
            use_container_width=True,
        )

    # ========================================================
    # PROCESS SUBMISSION
    # ========================================================

    if submit_button:

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        validation_errors = validate_startup_data(
            company_name=company_name,
            industry=industry,
            founder_count=founder_count,
            monthly_revenue=monthly_revenue,
            monthly_expenses=monthly_expenses,
            cash_balance=cash_balance,
        )

        if validation_errors:

            st.error(
                "Please correct the following problems "
                "before continuing:"
            )

            for error in validation_errors:
                st.write(f"• {error}")

            return

        # ----------------------------------------------------
        # FINANCIAL METRICS
        # ----------------------------------------------------

        financial_metrics = calculate_all_financial_metrics(
            monthly_revenue=monthly_revenue,
            monthly_expenses=monthly_expenses,
            cash_balance=cash_balance,
            current_assets=current_assets,
            current_liabilities=current_liabilities,
            total_debt=total_debt,
            total_equity=total_equity,
            revenue_growth_rate=revenue_growth_rate,
            customer_lifetime_value=customer_lifetime_value,
            customer_acquisition_cost=customer_acquisition_cost,
            churn_rate=churn_rate,
            financial_records_available=financial_records_available,
        )

        # ----------------------------------------------------
        # STARTUP RECORD
        # ----------------------------------------------------

        startup_record = {

            "company": {
                "company_name": company_name.strip(),
                "registration_number": registration_number.strip(),
                "founding_date": str(founding_date),
                "industry": industry.strip(),
                "startup_stage": startup_stage,
                "registration_status": registration_status,
                "employee_count": employee_count,
                "headquarters": headquarters.strip(),
                "website": website.strip(),
                "description": company_description.strip(),
            },

            "founders_and_team": {
                "founder_count": founder_count,
                "founder_experience_years": founder_experience_years,
                "previous_startup_experience": (
                    previous_startup_experience
                ),
                "industry_experience_years": industry_experience,
                "technical_team_strength": technical_team_strength,
                "business_team_strength": business_team_strength,
                "team_stability": team_stability,
                "key_person_dependency": key_person_dependency,
                "founder_details": founder_details.strip(),
            },

            "product": {
                "product_name": product_name.strip(),
                "problem_statement": problem_statement.strip(),
                "product_description": product_description.strip(),
                "product_stage": product_stage,
                "working_mvp": working_mvp,
                "intellectual_property": intellectual_property,
                "product_uniqueness": product_uniqueness,
                "technology_readiness": technology_readiness,
                "product_scalability": product_scalability,
                "unique_selling_proposition": (
                    unique_selling_proposition.strip()
                ),
            },

            "market": {
                "target_customers": target_customers.strip(),
                "total_addressable_market": (
                    total_addressable_market
                ),
                "serviceable_available_market": (
                    serviceable_available_market
                ),
                "market_growth_rate": market_growth_rate,
                "competitor_count": competitor_count,
                "competition_level": competition_level,
                "competitive_advantage_strength": (
                    competitive_advantage_strength
                ),
                "competitor_details": competitor_details.strip(),
            },

            "financial": {
                "monthly_revenue": monthly_revenue,
                "monthly_expenses": monthly_expenses,
                "cash_balance": cash_balance,
                "gross_profit": gross_profit,
                "current_assets": current_assets,
                "current_liabilities": current_liabilities,
                "total_debt": total_debt,
                "total_equity": total_equity,
                "revenue_growth_rate": revenue_growth_rate,
                "financial_records_available": (
                    financial_records_available
                ),
            },

            "customers": {
                "total_customers": total_customers,
                "new_customers_monthly": new_customers_monthly,
                "customers_lost_monthly": customers_lost_monthly,
                "customer_growth_rate": customer_growth_rate,
                "retention_rate": retention_rate,
                "churn_rate": churn_rate,
                "customer_acquisition_cost": (
                    customer_acquisition_cost
                ),
                "customer_lifetime_value": customer_lifetime_value,
                "major_customer_dependency": (
                    major_customer_dependency
                ),
            },

            "funding": {
                "previous_funding": previous_funding,
                "number_of_funding_rounds": (
                    number_of_funding_rounds
                ),
                "current_valuation": current_valuation,
                "funding_sought": funding_sought,
                "equity_offered": equity_offered,
                "investor_count": investor_count,
                "investor_details": investor_details.strip(),
                "use_of_funds": use_of_funds.strip(),
            },

            "legal_and_compliance": {
                "required_licenses_available": (
                    required_licenses_available
                ),
                "tax_compliance": tax_compliance,
                "founder_agreement": founder_agreement,
                "employee_agreements": employee_agreements,
                "pending_lawsuits": pending_lawsuits,
                "regulatory_issues": regulatory_issues,
                "privacy_policy_available": (
                    privacy_policy_available
                ),
                "data_security_measures": (
                    data_security_measures
                ),
                "legal_issue_details": (
                    legal_issue_details.strip()
                ),
            },

            "compliance": {
                "regulator_identified": regulator_identified,
                "regulatory_registration": (
                    regulatory_registration
                ),
                "required_licenses": required_licenses,
                "regulatory_penalties": regulatory_penalties,
                "kyc_implemented": kyc_implemented,
                "aml_implemented": aml_implemented,
                "transaction_monitoring": (
                    transaction_monitoring
                ),
                "suspicious_activity_process": (
                    suspicious_activity_process
                ),
                "data_encryption": data_encryption,
                "security_audit": security_audit,
                "pci_dss_compliant": pci_dss_compliant,
                "access_controls": access_controls,
                "incident_response_plan": (
                    incident_response_plan
                ),
                "fraud_detection": fraud_detection,
                "fraud_team": fraud_team,
                "fraud_incidents": fraud_incidents,
                "privacy_policy": privacy_policy,
                "customer_consent": customer_consent,
                "data_retention_policy": (
                    data_retention_policy
                ),
                "data_breaches": data_breaches,
            },

            "initial_risks": {
                "financial_risk": financial_risk_indicator,
                "market_risk": market_risk_indicator,
                "technology_risk": technology_risk_indicator,
                "team_risk": team_risk_indicator,
                "legal_risk": legal_risk_indicator,
                "customer_risk": customer_risk_indicator,
            },

            "calculated_metrics": financial_metrics,
        }

        # ====================================================
        # COMPLETE ANALYSIS
        # ====================================================

        try:

            with st.status(
                "Running complete startup due-diligence analysis...",
                expanded=True,
            ) as analysis_status:

                st.write("📊 Calculating financial metrics...")

                st.write("🎯 Calculating category scores...")

                scoring_result = calculate_due_diligence_scores(
                    startup_record
                )

                st.write("⚠️ Consolidating risk analysis...")

                risk_report = generate_risk_report(
                    startup_record=startup_record,
                    scoring_result=scoring_result,
                )

                st.write("💡 Generating investment recommendation...")

                recommendation_report = (
                    generate_recommendation_report(
                        startup_record=startup_record,
                        scoring_result=scoring_result,
                        risk_report=risk_report,
                    )
                )

                st.write("💾 Saving analysis results...")

                analysis_record = {
                    "startup_record": startup_record,
                    "scoring_result": scoring_result,
                    "risk_report": risk_report,
                    "recommendation_report": (
                        recommendation_report
                    ),
                }

                # Save startup data.
                st.session_state.startup_records.append(
                    startup_record
                )

                # Save complete analysis.
                st.session_state.analysis_history.append(
                    analysis_record
                )

                # Make latest result available.
                st.session_state.latest_analysis = (
                    analysis_record
                )

                analysis_status.update(
                    label="Due-diligence analysis completed successfully.",
                    state="complete",
                    expanded=False,
                )

            # =================================================
            # RESULTS
            # =================================================

            display_saved_record(startup_record)

            st.divider()

            st.subheader("🎯 Investment Assessment")

            with st.container(border=True):

                recommendation_col1, recommendation_col2 = (
                    st.columns(2)
                )

                with recommendation_col1:

                    st.metric(
                        label="Overall Due-Diligence Score",
                        value=(
                            f"{scoring_result['overall_score']:.2f}/100"
                        ),
                    )

                with recommendation_col2:

                    st.metric(
                        label="Investment Decision",
                        value=(
                            recommendation_report[
                                "investment_decision"
                            ]
                        ),
                    )

            # =================================================
            # SCORE BREAKDOWN
            # =================================================

            if "category_scores" in scoring_result:

                st.markdown("#### Score Breakdown")

                category_scores = scoring_result[
                    "category_scores"
                ]

                if category_scores:

                    score_columns = st.columns(
                        len(category_scores)
                    )

                    for column, (
                        category,
                        score,
                    ) in zip(
                        score_columns,
                        category_scores.items(),
                    ):

                        with column:

                            if isinstance(score, (int, float)):

                                st.metric(
                                    label=category.replace(
                                        "_",
                                        " "
                                    ).title(),
                                    value=f"{score:.1f}/100",
                                )

                                st.progress(
                                    min(
                                        max(
                                            float(score) / 100,
                                            0.0,
                                        ),
                                        1.0,
                                    )
                                )

                            else:

                                st.metric(
                                    label=category.replace(
                                        "_",
                                        " "
                                    ).title(),
                                    value=str(score),
                                )

            # =================================================
            # NAVIGATION
            # =================================================

            st.divider()

            st.subheader("📊 Continue Analysis")

            st.caption(
                "The complete startup analysis is now available "
                "from the Deep Analysis page."
            )

            navigation_col1, navigation_col2 = st.columns(2)

            with navigation_col1:

                st.page_link(
                    "pages/2_Startup_Analysis.py",
                    label="📊 Open Complete Startup Analysis",
                    use_container_width=True,
                )

            with navigation_col2:

                st.page_link(
                    "app.py",
                    label="🏠 Return to Executive Dashboard",
                    use_container_width=True,
                )

        except Exception as error:

            st.error(
                "The startup record could not be fully analysed."
            )

            with st.expander(
                "Technical error details"
            ):
                st.exception(error)

    # ========================================================
    # SESSION INFORMATION
    # ========================================================

    st.divider()

    saved_count = len(
        st.session_state.startup_records
    )

    history_count = len(
        st.session_state.analysis_history
    )

    info_col1, info_col2 = st.columns(2)

    with info_col1:

        st.caption(
            f"Startups saved during this session: {saved_count}"
        )

    with info_col2:

        st.caption(
            f"Completed analyses during this session: {history_count}"
        )


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()