# AI-Powered Startup Due Diligence Platform

An AI-powered startup due diligence platform developed to evaluate a startup's **financial health, regulatory compliance, business risks, and investment potential** through a structured and interactive interface.

The platform combines rule-based financial and risk analysis with an AI-powered assistant to provide meaningful insights and recommendations for startup evaluation.

## 🚀 Features

* **Startup Data Management**

  * Add and manage comprehensive startup information.
  * Capture company, founders, product, market, financial, customer, funding, legal, and compliance details.

* **Financial Health Analysis**

  * Profit/Loss analysis
  * Burn Rate calculation
  * Cash Runway estimation
  * Profit Margin
  * Current Ratio
  * Debt-to-Equity Ratio
  * Revenue-to-Expense Ratio
  * LTV-to-CAC Ratio
  * Overall financial health scoring

* **Compliance Analysis**

  * Regulatory Readiness
  * KYC & AML
  * Data Security
  * Fraud Prevention
  * Privacy & Legal Compliance
  * Compliance risk classification

* **Risk Analysis**

  * Identification and evaluation of major startup risks.
  * Risk categorisation based on business and operational factors.

* **Investment Scoring**

  * Generates an overall startup score based on financial, compliance, and risk-related parameters.
  * Helps assess the startup's overall investment potential.

* **AI-Powered Assistant**

  * Allows users to ask questions about the analysed startup.
  * Provides factual answers using existing startup analysis.
  * Uses AI reasoning for questions requiring deeper interpretation.
  * Includes error handling when external AI services are unavailable.

* **Interactive Dashboard**

  * Built with Streamlit.
  * Uses Plotly for interactive visualisations.
  * Presents financial, compliance, risk, and investment insights in an easy-to-understand format.

* **Recommendations**

  * Generates actionable recommendations based on the startup's financial condition, compliance status, and identified risks.

## 🏗️ System Architecture

```text
                    ┌─────────────────────┐
                    │    Streamlit UI     │
                    │                     │
                    │  Startup Data Input │
                    │  Startup Analysis   │
                    │  AI Assistant       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Analysis Engine   │
                    │                     │
                    │ Financial Analysis  │
                    │ Compliance Analysis │
                    │ Risk Analysis       │
                    │ Investment Scoring  │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Recommendations &   │
                    │   AI Assistant      │
                    └─────────────────────┘
```

## 🛠️ Tech Stack

* **Python** – Core application and analysis logic
* **Streamlit** – Interactive web application and dashboard
* **Pandas** – Data processing and manipulation
* **NumPy** – Numerical computations
* **Plotly** – Interactive data visualisation
* **Gemini API** – AI-powered reasoning and assistance

## 📁 Project Structure

```text
Startup-Due-Diligence/
│
├── api/
│   └── ai_assistant.py
│
├── assets/
│
├── data/
│
├── database/
│
├── models/
│
├── pages/
│   ├── 1_Add_Startup.py
│   ├── 2_Startup_Analysis.py
│   └── 3_AI_Assistant.py
│
├── reports/
│
├── src/
│   ├── compliance_engine.py
│   ├── financial_metrics.py
│   ├── recommendations.py
│   ├── risk_analysis.py
│   └── scoring_engine.py
│
├── tests/
│
├── app.py
└── README.md
```

## 📊 Analysis Modules

### Financial Analysis

The financial analysis engine evaluates the startup using key financial indicators and generates a financial health score based on:

* Profitability
* Revenue Growth
* Cash Runway
* Liquidity
* Debt Level
* Financial Record Quality

### Compliance Analysis

The compliance engine evaluates:

* Regulatory Readiness
* KYC & AML
* Data Security
* Fraud Prevention
* Privacy & Legal Compliance

The startup is classified into different compliance risk levels based on its score.

### Risk Analysis

The platform evaluates potential startup risks and provides a structured assessment to help identify areas that may require attention before investment.

### Investment Scoring

Financial performance, compliance, and risk factors are combined to generate an overall assessment of the startup's investment potential.

## 🤖 AI Assistant

The AI Assistant provides an interactive way to query startup analysis results.

The assistant follows a layered approach:

1. **Deterministic Analysis**

   * Answers factual questions directly from the startup's stored analysis and calculated metrics.

2. **AI Reasoning**

   * Uses the Gemini API for questions requiring reasoning or interpretation.

3. **Error Handling**

   * Handles API or connectivity failures gracefully and provides appropriate fallback responses.

## 🔄 Application Workflow

```text
Add Startup Information
          ↓
Store Startup Data
          ↓
Financial Analysis
          ↓
Compliance Analysis
          ↓
Risk Analysis
          ↓
Investment Scoring
          ↓
Recommendations
          ↓
AI-Powered Startup Assistant
```

## ▶️ How to Run

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Startup-Due-Diligence
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the Gemini API

Add your Gemini API key according to the project's configuration.

### 4. Run the Streamlit Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🎯 Project Outcome

The project successfully provides an integrated platform for **startup due diligence and investment evaluation**.

It combines structured startup data, financial analysis, compliance assessment, risk evaluation, investment scoring, actionable recommendations, and an AI-powered assistant into a single interactive application.

The platform provides users with a structured approach to understanding a startup's overall **financial condition, risk profile, compliance readiness, and investment potential**.

## 👨‍💻 Project Status

**✅ Completed**

The AI-Powered Startup Due Diligence Platform has been successfully developed and implemented as part of the internship project.

## 📌 Future Enhancements

Potential future improvements include:

* Advanced predictive risk modelling
* Machine-learning-based investment scoring
* Real-time financial data integration
* Automated startup report generation
* Authentication and role-based access control
* Cloud deployment
* Advanced AI-driven investment recommendations
