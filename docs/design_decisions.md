# PayGuard AI - Key Engineering Design Decisions

This document outlines key technical trade-offs and rationale behind PayGuard AI's system design.

---

## 1. Why Random Forest instead of a Deep Neural Network?
- **Interpretability & Feature Importances**: Random Forest provides exact tree-based feature importances and decision paths required for XAI (Explainable AI).
- **Tabular Data Performance**: Ensemble decision trees consistently outperform neural networks on structured tabular transaction datasets of 25,000 samples.
- **Inference Speed**: Sub-millisecond CPU latency (< 2ms) makes Random Forest ideal for real-time payment gateway checkout pipelines.

---

## 2. Why Synthetic Data?
- **Privacy & PCI-DSS Compliance**: Real payment records contain sensitive PII, PAN numbers, and financial data. Synthetic data allows full architectural prototyping without privacy violations.
- **Controlled Failure Distributions**: Synthetic generation enables simulating rare transient network latency spikes and edge-case retry fatigue conditions.

---

## 3. Why Separate the AI Agent Workflow from the ML Model?
- **Safety & Business Rules**: An ML model outputs raw probabilities (e.g., 0.78). The agent contextualizes this probability against business constraints (e.g., stopping retries if 3 prior attempts failed, regardless of high probability).
- **Modular Maintainability**: Updating failure code taxonomy or adding new payment methods does not require retraining the ML model.

---

## 4. How Did We Prevent Data Leakage?
- Features available **BEFORE** retry (pre-retry latency, user history rate, error taxonomy) were strictly separated from the outcome **AFTER** retry (`retry_success`). The model predicts the outcome without ever having visibility into it during training.

---

## 5. Why Should the Recommendation Engine Not Blindly Follow Predictions?
- A high retry probability (e.g. 80%) on a 4th consecutive failed attempt is unsafe due to rate limits and bank fraud locks. The recommendation engine applies safety heuristics (`DO_NOT_RETRY_IMMEDIATELY`) to protect the customer.
