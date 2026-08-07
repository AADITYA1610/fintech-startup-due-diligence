from __future__ import annotations

import streamlit as st

from api.ai_assistant import ask_ai_assistant


st.set_page_config(
    page_title="AI Due Diligence Assistant",
    page_icon="🤖",
    layout="wide",
)


# ============================================================
# SESSION STATE
# ============================================================

if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []

if "latest_analysis" not in st.session_state:
    st.session_state.latest_analysis = None

if "ai_chat_history" not in st.session_state:
    st.session_state.ai_chat_history = []


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("Navigation")

    st.page_link(
        "app.py",
        label="Dashboard",
        icon="🏠",
    )

    st.page_link(
        "pages/1_Add_Startup.py",
        label="Add Startup",
        icon="➕",
    )

    st.page_link(
        "pages/2_Startup_Analysis.py",
        label="Startup Analysis",
        icon="📊",
    )

    st.page_link(
        "pages/3_AI_Assistant.py",
        label="AI Assistant",
        icon="🤖",
    )

    st.divider()

    st.caption(
        "AI Due Diligence Assistant"
    )


# ============================================================
# HEADER
# ============================================================

st.title("🤖 AI Due Diligence Assistant")

st.markdown(
    """
    Ask questions about the startup's financial health,
    risks, compliance, scoring and investment recommendation.

    The assistant uses the **existing due-diligence analysis**
    as its primary source of information.
    """
)

st.divider()


# ============================================================
# CHECK ANALYSIS
# ============================================================

analysis = st.session_state.latest_analysis

if not analysis:

    st.warning(
        "No startup analysis is available yet."
    )

    st.info(
        "Please analyse a startup first from the "
        "'Add Startup' page."
    )

    st.stop()


# ============================================================
# STARTUP INFORMATION
# ============================================================

startup_record = analysis.get(
    "startup_record",
    {},
)

company_data = startup_record.get(
    "company",
    {},
)

company_name = company_data.get(
    "company_name",
    "Unnamed Startup",
)


st.subheader(
    f"Currently analysing: {company_name}"
)


# ============================================================
# QUICK QUESTIONS
# ============================================================

st.markdown("### Quick Questions")

quick_questions = [
    "Why did this startup receive its current score?",
    "What are the biggest risks?",
    "Should an investor consider this startup?",
    "What should the founders improve first?",
    "Explain the compliance issues.",
    "Give me a short investor summary.",
]


cols = st.columns(3)

for index, question in enumerate(
    quick_questions
):

    with cols[index % 3]:

        if st.button(
            question,
            key=f"quick_question_{index}",
            use_container_width=True,
        ):

            st.session_state.ai_chat_history.append(
                {
                    "role": "user",
                    "content": question,
                }
            )

            with st.spinner(
                "Analysing the startup..."
            ):

                try:

                    answer = ask_ai_assistant(
                        question=question,
                        analysis=analysis,
                    )

                except Exception as error:

                    answer = (
                        "I couldn't connect to the AI "
                        "assistant right now.\n\n"
                        f"Error: {error}"
                    )

            st.session_state.ai_chat_history.append(
                {
                    "role": "assistant",
                    "content": answer,
                }
            )

            st.rerun()


st.divider()


# ============================================================
# CHAT HISTORY
# ============================================================

st.subheader("Conversation")

if not st.session_state.ai_chat_history:

    st.info(
        "Ask a question below to begin."
    )

else:

    for message in st.session_state.ai_chat_history:

        with st.chat_message(
            message["role"]
        ):

            st.markdown(
                message["content"]
            )


# ============================================================
# CHAT INPUT
# ============================================================

question = st.chat_input(
    "Ask about this startup..."
)


if question:

    st.session_state.ai_chat_history.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner(
            "Analysing the startup..."
        ):

            try:

                answer = ask_ai_assistant(
                    question=question,
                    analysis=analysis,
                )

            except Exception as error:

                answer = (
                    "I couldn't connect to the AI "
                    "assistant right now.\n\n"
                    f"Error: {error}"
                )

        st.markdown(answer)

    st.session_state.ai_chat_history.append(
        {
            "role": "assistant",
            "content": answer,
        }
    )