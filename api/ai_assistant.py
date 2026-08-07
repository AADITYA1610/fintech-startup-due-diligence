from __future__ import annotations

import os
import re
from typing import Any

from dotenv import load_dotenv
from google import genai


load_dotenv()


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# ============================================================
# GEMINI CLIENT
# ============================================================

def create_gemini_client() -> genai.Client:
    """Create and return a Gemini API client."""

    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is not configured. "
            "Add it to the .env file."
        )

    return genai.Client(
        api_key=GEMINI_API_KEY
    )


# ============================================================
# HELPERS
# ============================================================

def _safe_float(value: Any) -> float | None:
    """Convert a value to float safely."""

    try:
        if value is None or value == "":
            return None

        return float(value)

    except (TypeError, ValueError):
        return None


def _format_number(value: Any) -> str:
    """Format numeric values for display."""

    number = _safe_float(value)

    if number is None:
        return str(value)

    if number.is_integer():
        return f"{int(number):,}"

    return f"{number:,.2f}"


def _find_value(
    data: Any,
    possible_keys: set[str],
) -> Any:
    """
    Recursively search a nested dictionary/list for a key.

    This makes the assistant less dependent on the exact
    structure of the analysis dictionary.
    """

    if isinstance(data, dict):

        for key, value in data.items():

            normalized_key = (
                str(key)
                .strip()
                .lower()
                .replace("-", "_")
                .replace(" ", "_")
            )

            if normalized_key in possible_keys:
                return value

        for value in data.values():

            result = _find_value(
                value,
                possible_keys,
            )

            if result is not None:
                return result

    elif isinstance(data, list):

        for item in data:

            result = _find_value(
                item,
                possible_keys,
            )

            if result is not None:
                return result

    return None


def _get_startup_name(
    analysis: dict[str, Any],
) -> str:
    """Get startup/company name."""

    value = _find_value(
        analysis,
        {
            "company_name",
            "startup_name",
            "name",
        },
    )

    if value:
        return str(value)

    return "the startup"


# ============================================================
# DIRECT FACTUAL ANSWERS
# ============================================================

def answer_factual_question(
    question: str,
    analysis: dict[str, Any],
) -> str | None:
    """
    Answer simple factual questions directly from the
    existing analysis without using Gemini.

    Returns None when the question requires reasoning.
    """

    question_lower = question.lower().strip()

    # --------------------------------------------------------
    # STARTUP NAME
    # --------------------------------------------------------

    if (
        "company name" in question_lower
        or "startup name" in question_lower
        or question_lower in {
            "what is the company?",
            "what is the startup?",
            "who is the company?",
        }
    ):

        return (
            f"The startup is **{_get_startup_name(analysis)}**."
        )

    # --------------------------------------------------------
    # MONTHLY REVENUE
    # --------------------------------------------------------

    if (
        "monthly revenue" in question_lower
        or "revenue per month" in question_lower
    ):

        value = _find_value(
            analysis,
            {
                "monthly_revenue",
            },
        )

        if value is not None:
            return (
                f"The startup's monthly revenue is "
                f"**{_format_number(value)}**."
            )

        return (
            "Monthly revenue is not available in the "
            "current analysis."
        )

    # --------------------------------------------------------
    # TOTAL / CURRENT REVENUE
    # --------------------------------------------------------

    if (
        "revenue" in question_lower
        and not any(
            phrase in question_lower
            for phrase in [
                "growth",
                "expense",
                "profit",
                "margin",
            ]
        )
    ):

        value = _find_value(
            analysis,
            {
                "monthly_revenue",
                "total_revenue",
                "annual_revenue",
                "revenue",
            },
        )

        if value is not None:

            return (
                f"The revenue reported in the analysis is "
                f"**{_format_number(value)}**."
            )

        return (
            "Revenue information is not available in the "
            "current analysis."
        )

    # --------------------------------------------------------
    # MONTHLY EXPENSES
    # --------------------------------------------------------

    if (
        "monthly expenses" in question_lower
        or "monthly expense" in question_lower
        or "expenses per month" in question_lower
    ):

        value = _find_value(
            analysis,
            {
                "monthly_expenses",
            },
        )

        if value is not None:
            return (
                f"The startup's monthly expenses are "
                f"**{_format_number(value)}**."
            )

        return (
            "Monthly expenses are not available in the "
            "current analysis."
        )

    # --------------------------------------------------------
    # PROFIT / LOSS
    # --------------------------------------------------------

    if (
        "profit or loss" in question_lower
        or question_lower in {
            "what is the profit?",
            "what is the loss?",
            "is it profitable?",
        }
    ):

        value = _find_value(
            analysis,
            {
                "profit_loss",
            },
        )

        if value is not None:

            number = _safe_float(value)

            if number is not None:

                if number > 0:
                    return (
                        f"The startup currently reports a "
                        f"monthly profit of **{_format_number(number)}**."
                    )

                if number < 0:
                    return (
                        f"The startup currently reports a "
                        f"monthly loss of **{_format_number(abs(number))}**."
                    )

                return (
                    "The startup currently reports "
                    "**break-even operations**."
                )

        return (
            "Profit/loss information is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # PROFIT MARGIN
    # --------------------------------------------------------

    if "profit margin" in question_lower:

        value = _find_value(
            analysis,
            {
                "profit_margin_percentage",
                "profit_margin",
            },
        )

        if value is not None:

            return (
                f"The reported profit margin is "
                f"**{_format_number(value)}%**."
            )

        return (
            "Profit margin information is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # BURN RATE
    # --------------------------------------------------------

    if (
        "burn rate" in question_lower
        or "cash burn" in question_lower
    ):

        value = _find_value(
            analysis,
            {
                "burn_rate",
                "monthly_burn_rate",
                "net_burn_rate",
            },
        )

        if value is not None:

            return (
                f"The startup's current monthly burn rate is "
                f"**{_format_number(value)}**."
            )

        return (
            "Burn-rate information is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # CASH RUNWAY
    # --------------------------------------------------------

    if (
        "cash runway" in question_lower
        or "runway" in question_lower
    ):

        value = _find_value(
            analysis,
            {
                "cash_runway_months",
                "runway_months",
            },
        )

        if value is not None:

            return (
                f"The startup has approximately "
                f"**{_format_number(value)} months** of cash runway."
            )

        return (
            "Cash-runway information is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # FINANCIAL HEALTH SCORE
    # --------------------------------------------------------

    if (
        "financial health score" in question_lower
        or "financial score" in question_lower
    ):

        value = _find_value(
            analysis,
            {
                "financial_health_score",
            },
        )

        if value is not None:

            return (
                f"The financial health score is "
                f"**{_format_number(value)}/100**."
            )

        return (
            "The financial health score is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # DUE DILIGENCE SCORE
    # --------------------------------------------------------

    if (
        "due diligence score" in question_lower
        or "due-diligence score" in question_lower
        or "overall score" in question_lower
    ):

        value = _find_value(
            analysis,
            {
                "due_diligence_score",
                "overall_score",
                "total_score",
            },
        )

        if value is not None:

            return (
                f"The startup's due-diligence score is "
                f"**{_format_number(value)}/100**."
            )

        return (
            "The due-diligence score is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # RISK SCORE
    # --------------------------------------------------------

    if (
        "risk score" in question_lower
        or "overall risk" in question_lower
    ):

        value = _find_value(
            analysis,
            {
                "overall_risk_score",
                "risk_score",
            },
        )

        if value is not None:

            return (
                f"The startup's overall risk score is "
                f"**{_format_number(value)}/100**."
            )

        return (
            "The overall risk score is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # RISK LEVEL
    # --------------------------------------------------------

    if (
        "risk level" in question_lower
        or question_lower in {
            "how risky is it?",
            "how risky is this startup?",
        }
    ):

        value = _find_value(
            analysis,
            {
                "overall_risk_level",
                "risk_level",
            },
        )

        if value is not None:

            return (
                f"The startup is classified as "
                f"**{value}**."
            )

        return (
            "The risk level is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # INVESTMENT DECISION
    # --------------------------------------------------------

    if (
        "investment decision" in question_lower
        or "investment recommendation" in question_lower
        or question_lower in {
            "should i invest?",
            "should we invest?",
            "is it recommended?",
        }
    ):

        value = _find_value(
            analysis,
            {
                "investment_decision",
                "recommendation",
            },
        )

        if value is not None:

            return (
                f"The platform's investment recommendation is "
                f"**{value}**."
            )

        return (
            "The investment recommendation is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # CUSTOMER COUNT
    # --------------------------------------------------------

    if (
        "number of customers" in question_lower
        or "total customers" in question_lower
        or "customer base" in question_lower
        or "how many customers" in question_lower
    ):

        value = _find_value(
            analysis,
            {
                "total_customers",
                "customer_count",
                "customers",
            },
        )

        if value is not None:

            return (
                f"The startup has **{_format_number(value)} "
                f"customers** according to the analysis."
            )

        return (
            "Customer-count information is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # CHURN
    # --------------------------------------------------------

    if "churn" in question_lower:

        value = _find_value(
            analysis,
            {
                "churn_rate",
            },
        )

        if value is not None:

            return (
                f"The reported customer churn rate is "
                f"**{_format_number(value)}%**."
            )

        return (
            "Customer churn information is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # LTV / CAC
    # --------------------------------------------------------

    if (
        "ltv cac" in question_lower
        or "ltv/cac" in question_lower
        or "ltv-to-cac" in question_lower
        or "customer lifetime value to acquisition" in question_lower
    ):

        value = _find_value(
            analysis,
            {
                "ltv_cac_ratio",
                "ltv_to_cac_ratio",
            },
        )

        if value is not None:

            return (
                f"The LTV-to-CAC ratio is "
                f"**{_format_number(value)}**."
            )

        return (
            "The LTV-to-CAC ratio is not available "
            "in the current analysis."
        )

    # --------------------------------------------------------
    # NO DIRECT ANSWER
    # --------------------------------------------------------

    return None


# ============================================================
# ANALYSIS CONTEXT
# ============================================================

def build_analysis_context(
    analysis: dict[str, Any],
) -> str:
    """
    Convert the startup analysis into structured context
    for Gemini.

    The full existing analysis is retained so Gemini can
    explain complex relationships between different modules.
    """

    startup_record = analysis.get(
        "startup_record",
        {},
    )

    scoring_result = analysis.get(
        "scoring_result",
        {},
    )

    risk_report = analysis.get(
        "risk_report",
        {},
    )

    recommendation_report = analysis.get(
        "recommendation_report",
        {},
    )

    financial_metrics = analysis.get(
        "financial_metrics",
        analysis.get(
            "financial_report",
            {},
        ),
    )

    compliance_report = analysis.get(
        "compliance_report",
        analysis.get(
            "compliance_result",
            {},
        ),
    )

    return f"""
STARTUP DUE DILIGENCE ANALYSIS

==================================================
STARTUP INFORMATION
==================================================

{startup_record}

==================================================
FINANCIAL ANALYSIS
==================================================

{financial_metrics}

==================================================
COMPLIANCE ANALYSIS
==================================================

{compliance_report}

==================================================
SCORING RESULT
==================================================

{scoring_result}

==================================================
RISK ANALYSIS
==================================================

{risk_report}

==================================================
INVESTMENT RECOMMENDATION
==================================================

{recommendation_report}
"""


# ============================================================
# GEMINI ASSISTANT
# ============================================================

def ask_gemini(
    question: str,
    analysis: dict[str, Any],
) -> str:
    """Send an analytical question to Gemini."""

    client = create_gemini_client()

    analysis_context = build_analysis_context(
        analysis
    )

    system_instruction = """
You are an AI Due Diligence Assistant inside a
startup investment analysis platform.

Your job is to help an investor understand the
startup's existing due-diligence analysis.

IMPORTANT RULES:

1. Use the provided analysis as the primary source
   of truth.

2. Do not invent financial figures, risks,
   compliance information, traction, founders,
   customers or other startup information.

3. Do not change or override the platform's
   calculated scores.

4. Explain WHY a score, risk or recommendation
   exists when the user asks.

5. If information is unavailable, clearly say
   that it is not available in the analysis.

6. You may provide analytical opinions, but clearly
   distinguish them from facts contained in the report.

7. Keep answers concise and investor-friendly.

8. When discussing investment decisions, remind the
   user that the platform provides analytical support
   and not guaranteed investment advice.

9. If the user asks something unrelated to the startup,
   politely explain that you are specialized in
   startup due diligence.

10. Prefer structured answers using short paragraphs
    or bullet points when appropriate.
"""

    prompt = f"""
{system_instruction}

{analysis_context}

USER QUESTION:
{question}

Provide a clear answer based only on the startup analysis.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )

    return response.text or (
        "I could not generate a response right now."
    )


# ============================================================
# MAIN AI ASSISTANT
# ============================================================

def ask_ai_assistant(
    question: str,
    analysis: dict[str, Any],
) -> str:
    """
    Main entry point for the AI assistant.

    Simple factual questions are answered locally.

    More complex questions are sent to Gemini.
    """

    question = question.strip()

    if not question:
        return "Please enter a question."

    # --------------------------------------------------------
    # FIRST: TRY DETERMINISTIC LOCAL ANSWER
    # --------------------------------------------------------

    factual_answer = answer_factual_question(
        question=question,
        analysis=analysis,
    )

    if factual_answer is not None:
        return factual_answer

    # --------------------------------------------------------
    # SECOND: USE GEMINI FOR REASONING
    # --------------------------------------------------------

    try:

        return ask_gemini(
            question=question,
            analysis=analysis,
        )

    except Exception as error:

        error_text = str(error)

        # -----------------------------------------------
        # QUOTA / RATE LIMIT
        # -----------------------------------------------

        if (
            "429" in error_text
            or "RESOURCE_EXHAUSTED" in error_text
            or "quota" in error_text.lower()
        ):

            return (
                "The AI reasoning service is temporarily "
                "unavailable because the Gemini API quota "
                "has been reached.\n\n"
                "You can still ask factual questions such as "
                "**revenue, expenses, profit, risk score, "
                "financial score, customer count or investment "
                "decision**, which are answered directly from "
                "the platform's analysis."
            )

        # -----------------------------------------------
        # MODEL NOT FOUND
        # -----------------------------------------------

        if (
            "404" in error_text
            or "NOT_FOUND" in error_text
        ):

            return (
                "The configured Gemini model is currently "
                "unavailable for this API project.\n\n"
                "The platform's local analysis features are "
                "still available, but AI reasoning requires "
                "a supported Gemini model."
            )

        # -----------------------------------------------
        # GENERAL ERROR
        # -----------------------------------------------

        return (
            "I couldn't generate the AI response right now.\n\n"
            "Please try again later."
        )