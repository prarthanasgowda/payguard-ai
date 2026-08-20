# PayGuard AI - 30 Viva & Technical Interview Questions & Answers

### 1. Why did you choose this problem?
Payment failure is a multi-billion dollar problem in fintech. Generic error messages cause cart abandonment and unnecessary customer support tickets. PayGuard AI transforms vague errors into explainable, actionable intelligence.

### 2. Why ML?
Payment retry success is non-linear and probabilistic. Rule-based systems fail to weigh interactions between network latency spikes, payment methods, user transaction velocity, and historical success rates.

### 3. Why an AI agent architecture instead of just a raw ML model?
An ML model outputs a raw probability (e.g. 0.78). An AI agent contextualizes this prediction with failure root-cause taxonomy, user history, confidence estimation, and safety rules (e.g., stopping retries if 3 attempts already failed).

### 4. What is the difference between an agent and an ML model?
An ML model performs function approximation ($y = f(x)$). An agent coordinates multi-step workflows: validating input, invoking domain modules, evaluating uncertainty, generating natural language explanations, and choosing business actions.

### 5. How was your dataset generated?
We generated 25,000 synthetic transaction records using realistic joint probability distributions mapping latency, error codes, payment methods, and user history to retry success outcomes.

### 6. How did you avoid data leakage?
We strictly separated pre-retry features (available at failure time) from the post-retry target label (`retry_success`). No post-retry signals were included in the training feature matrix.

### 7. Why did you choose Random Forest over Logistic Regression and Gradient Boosting?
Random Forest achieved the highest ROC-AUC (0.8624) and F1-score (0.7953) on 5,000 held-out test samples, while offering fast CPU inference (< 2ms) and native tree feature importances.

### 8. What does ROC-AUC mean?
Receiver Operating Characteristic Area Under Curve measures the model's ability to distinguish between successful retries (class 1) and failed retries (class 0) across all classification thresholds. A score of 0.8624 indicates strong discriminative power.

### 9. Why can accuracy be misleading in payment failure classification?
In imbalanced failure datasets (e.g., 95% declines), a dummy model predicting all declines achieves 95% accuracy. ROC-AUC and F1-score evaluate precision and recall balance properly.

### 10. How do you calculate retry probability?
The Random Forest classifier outputs calibrated class probabilities (`predict_proba`) representing the ratio of decision trees in the ensemble voting for `retry_success = 1`.

### 11. What does confidence mean in PayGuard AI?
Confidence measures system certainty based on model probability distance from 0.50, historical data volume, and failure taxonomy clarity.

### 12. How does explainability work in PayGuard AI?
The Explanation Engine inspects feature attributions, identifying positive factors (+), negative factors (−), and the single most influential signal.

### 13. How does the recommendation engine work?
It synthesizes failure category, historical velocity, model probability, and uncertainty to select an action code (`RETRY_NOW`, `WAIT_AND_RETRY`, `TRY_ANOTHER_METHOD`, `CHECK_PAYMENT_DETAILS`, `DO_NOT_RETRY_IMMEDIATELY`, `INSUFFICIENT_INFORMATION`).

### 14. What happens when the model is uncertain?
The Uncertainty Layer flags `Low` confidence, causing the recommendation engine to output `INSUFFICIENT_INFORMATION` and advise customer support verification.

### 15. What are the main limitations of this system?
It operates on synthetic data. Real production deployment requires live gateway API integrations and real-world payment telemetry.

### 16. How would you deploy this in production?
As a high-throughput microservice behind API gateways, processing gateway webhook failure events via Redis / Kafka queues.

### 17. How would you monitor model drift?
By tracking Population Stability Index (PSI) and monitoring daily ROC-AUC / F1 metrics against ground-truth retry outcomes.

### 18. How would this work with real payment gateway data?
By consuming webhook events (e.g. Razorpay `payment.failed` webhooks) and enriching payload data with merchant history databases.

### 19. What would you change for production?
Implement SHAP values for exact local explanations, add Redis caching, and deploy containerized Docker services on Kubernetes.

### 20. Why not use a Large Language Model (LLM) for the agent?
LLMs are slow (> 1-2 seconds) and non-deterministic for real-time payment checkout latencies (< 50ms). Modular deterministic agent logic with standard ML ensures fast, reproducible results.

### 21. How do you handle missing fields in the payload?
The `ValidationService` sanitizes inputs and applies fallback defaults while flagging critical errors.

### 22. What is retry fatigue?
When a customer repeatedly attempts payment on a failing card/account. PayGuard AI detects `previous_retry_count >= 3` and enforces `DO_NOT_RETRY_IMMEDIATELY`.

### 23. What failure categories are supported?
`TEMPORARY`, `USER_ACTION_REQUIRED`, `PERSISTENT`, and `UNKNOWN`.

### 24. How does the system differentiate temporary vs persistent failures?
Temporary failures stem from network timeouts or bank server load; persistent failures stem from account balance or card limit restrictions.

### 25. Is any sensitive credit card data stored?
No. The system operates strictly on non-PII operational telemetry.

### 26. What database is used for history?
SQLite (`database/payguard.db`), storing synthetic investigation logs and full result JSON objects.

### 27. What web framework powers the application?
Flask (Python 3.12) with modular REST API endpoints and Jinja2 templates.

### 28. What frontend libraries are used?
Vanilla CSS design system, asynchronous JavaScript (`fetch`), and Chart.js for visualization dashboards.

### 29. How is the codebase tested?
Pytest unit tests in `tests/` covering validation, model inference, recommendation logic, and agent orchestration (100% pass rate).

### 30. What makes PayGuard AI suitable for Razorpay?
It directly addresses payment checkout conversion, reduces cart abandonment, and provides merchant-level failure intelligence.
