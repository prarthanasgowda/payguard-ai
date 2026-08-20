# PayGuard AI 🛡️
> **AI-Powered Payment Failure Investigation, Explanation & Retry Intelligence Agent**  
> *Built for the Razorpay AI Builder Internship Buildathon*

![Prototype Banner](https://img.shields.io/badge/Status-Prototype%20Using%20Synthetic%20Data-blue)
![Python Version](https://img.shields.io/badge/Python-3.12-green)
![Model ROC-AUC](https://img.shields.io/badge/ROC--AUC-0.8624-success)
![Tests](https://img.shields.io/badge/Tests-11%20Passed-brightgreen)

---

## 1. Product Story & Philosophy

> *“I did not start with an AI model. I started with a real user problem.”*

Payment failures create uncertainty and panic. When a transaction fails at checkout, users and support agents usually see generic messages such as:
- *Payment failed*
- *Transaction declined*
- *Try again later*
- *Something went wrong*

These vague error messages cause repeated blind retries, bank rate-limiting, and cart abandonment. **PayGuard AI** transforms payment failure UX by building an intelligent investigation agent that asks and answers:
1. **WHY** did the payment fail?
2. **HOW confident** are we about the explanation?
3. **Is the failure likely temporary** or persistent?
4. **If the user retries**, what is the estimated probability of success?
5. **What should the user or merchant do next?**

---

## 2. Multi-Agent System Architecture

```mermaid
flowchart TD
    PF[Payment Failure Input] --> IV[Input Validation & Context Enrichment]
    IV --> PIA[Payment Investigation Agent]
    
    subgraph Modular Agent Workflow
        PIA --> FA[Failure Analysis Module]
        PIA --> CA[Context Analyzer]
        PIA --> ML[ML Retry Prediction Model]
        
        FA --> UL[Uncertainty & Confidence Layer]
        CA --> UL
        ML --> UL
        
        UL --> EE[Explanation Engine]
        UL --> RE[Recommendation Engine]
    end
    
    EE --> OUT[Structured Result & Human-Friendly Insights]
    RE --> OUT
    OUT --> DB[(SQLite Investigation History)]
    OUT --> UI[Fintech Intelligence Dashboard]
```

---

## 3. Modular Agent Workflow

- **Payment Investigation Agent (`agents/payment_agent.py`)**: Master coordinator orchestrating end-to-end investigation steps.
- **Failure Analysis Module (`agents/failure_analyzer.py`)**: Categorizes root causes into `TEMPORARY`, `USER_ACTION_REQUIRED`, `PERSISTENT`, or `UNKNOWN`.
- **Context Analyzer (`agents/context_analyzer.py`)**: Evaluates user history, transaction velocity, retry fatigue, and network latency signals.
- **Uncertainty & Confidence Layer (`agents/uncertainty_layer.py`)**: Calibrates prediction confidence (`High`, `Moderate`, `Low`) based on probability margins and data volume.
- **Explanation Engine (`agents/explanation_engine.py`)**: Attributes positive factors (+), negative factors (−), and identifies the top influential signal.
- **Recommendation Engine (`agents/recommendation_engine.py`)**: Next-Best-Action decision engine selecting actions (`RETRY_NOW`, `WAIT_AND_RETRY`, `TRY_ANOTHER_METHOD`, `CHECK_PAYMENT_DETAILS`, `DO_NOT_RETRY_IMMEDIATELY`, `INSUFFICIENT_INFORMATION`).

---

## 4. Machine Learning & Zero Data Leakage

### Synthetic Dataset (`data/generate_data.py`)
- **25,000 synthetic payment failure records** generated with realistic probabilistic distributions.
- **Zero Data Leakage**: Training features consist strictly of pre-retry signals observable at failure time. The post-retry outcome (`retry_success`) is isolated as the target variable.

### Model Comparison Results (5,000 Test Samples)

| Model Candidate | Accuracy | Precision | Recall | F1-Score | ROC-AUC | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Logistic Regression** | 80.56% | 0.8120 | 0.7774 | 0.7943 | 0.8622 | Evaluated |
| **Random Forest** | **80.64%** | **0.8135** | **0.7778** | **0.7953** | **0.8624** | **Selected** |
| **Gradient Boosting** | 80.34% | 0.8123 | 0.7695 | 0.7903 | 0.8617 | Evaluated |

**Selection Evidence**: Random Forest was selected as the production model because it achieved the top ROC-AUC (0.8624) and F1-score (0.7953) while maintaining fast sub-millisecond CPU inference.

---

## 5. Next-Best-Action Decision Engine

| Recommendation | Trigger Condition | Recommended Action |
| :--- | :--- | :--- |
| **`RETRY_NOW`** | High retry prob (≥70%), `TEMPORARY` category, retries ≤ 1 | Attempt immediate retry |
| **`WAIT_AND_RETRY`** | `TEMPORARY` failure, elevated latency (>1500ms) | Wait 60 seconds before retrying |
| **`TRY_ANOTHER_METHOD`** | `PERSISTENT` failure (e.g. Insufficient Funds) | Switch payment method (Card/UPI) |
| **`CHECK_PAYMENT_DETAILS`** | `USER_ACTION_REQUIRED` (PIN, OTP, Auth) | Re-enter credentials / Update card |
| **`DO_NOT_RETRY_IMMEDIATELY`** | Prior retries ≥ 3 | Pause retries to prevent account locks |
| **`INSUFFICIENT_INFORMATION`** | Unknown category or low confidence | Check status with bank/merchant |

---

## 6. Project Structure

```
payguard-ai/
│
├── app.py                      # Flask web application & REST APIs
├── config.py                   # Environment & path constants
├── requirements.txt            # Python dependencies
├── README.md                   # Core product documentation
├── .gitignore
│
├── data/
│   ├── generate_data.py        # 25,000 synthetic payment dataset generator
│   └── payments.csv            # Generated dataset
│
├── models/
│   ├── train.py                # ML pipeline training & comparison script
│   ├── model.pkl               # Saved Random Forest model pipeline
│   ├── preprocessing.pkl       # Saved scikit-learn preprocessor
│   └── metrics.json            # Model evaluation metrics & feature importances
│
├── agents/
│   ├── payment_agent.py        # Master Payment Investigation Agent
│   ├── failure_analyzer.py     # Root-cause taxonomy module
│   ├── context_analyzer.py     # User history & velocity context module
│   ├── explanation_engine.py   # Explainable AI (XAI) engine
│   ├── recommendation_engine.py# Next-Best-Action decision engine
│   └── uncertainty_layer.py    # Prediction confidence estimator
│
├── services/
│   ├── prediction_service.py   # Model inference service
│   ├── validation_service.py   # Input payload validation service
│   ├── history_service.py      # SQLite history service
│   └── demo_scenarios.py       # 5 interactive demo center scenarios
│
├── database/
│   ├── database.py             # SQLite database connection & schema
│   └── payguard.db             # Local SQLite database file
│
├── templates/
│   ├── layout.html             # Base layout template
│   ├── index.html              # Main analytics dashboard
│   ├── analyze.html            # Investigation form & demo center
│   ├── result.html             # Investigation result screen
│   ├── history.html            # Investigation log history
│   ├── model.html              # ML Model insights dashboard
│   ├── about.html              # Product story & architecture
│   └── error.html              # Graceful error page
│
├── static/
│   ├── css/style.css           # Razorpay-inspired fintech design system
│   └── js/app.js               # Async form handling & loader UI
│
├── tests/
│   ├── test_agent.py           # Multi-agent end-to-end unit tests
│   ├── test_model.py           # Model inference & data leakage tests
│   ├── test_validation.py      # Input validation unit tests
│   └── test_recommendation.py  # Recommendation decision unit tests
│
└── docs/
    ├── architecture.md         # Detailed system architecture
    ├── ml_pipeline.md          # ML methodology & leak prevention
    ├── agent_design.md         # Agent decision matrix
    ├── design_decisions.md     # Technical trade-offs & rationale
    ├── demo_script.md          # 3-minute demo script
    ├── presentation.md         # 12-slide presentation structure
    ├── interview_questions.md  # 30 technical Q&As for viva
    ├── pitch.md                # 60-second pitch
    └── resume.md               # Resume bullet points
```

---

## 7. How to Run the Project

### Prerequisites
- Python 3.11+ or 3.12

### Installation & Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Generate Synthetic Data & Train ML Models**:
   ```bash
   python data/generate_data.py
   python models/train.py
   ```

3. **Run Automated Test Suite**:
   ```bash
   pytest tests/
   ```

4. **Start Web Application**:
   ```bash
   python app.py
   ```
   Open your browser at `http://localhost:5000`.

---

## 8. Responsible AI & Prototype Limitations

- **Synthetic Data**: The dataset and metrics are generated from realistic synthetic probabilistic distributions.
- **Non-Authorization**: Predictions represent statistical estimates, not payment authorization guarantees.
- **Production Scope**: Production deployment would require live payment gateway webhook integrations, Redis queues, and continuous model drift monitoring.
