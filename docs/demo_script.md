# PayGuard AI - 3-Minute Product Demo Script

**Target Audience**: Razorpay Buildathon Evaluation Panel

---

### 0:00 – 0:30 | Problem Statement
"Hello! When a payment fails, customers and merchants usually see generic messages like 'Payment Failed' or 'Try Again Later'. This creates panic and leads to repeated failing retries or abandoned carts. PayGuard AI fixes this by transforming vague error messages into an explainable investigation system that tells you *why* it failed, *how confident* we are, and *what action to take next*."

---

### 0:30 – 1:15 | Failure Investigation Form & Live Execution
"Let's navigate to the **Investigate** screen. I'll select **Demo Scenario 1: Temporary Network Timeout**. Notice how the form auto-populates with a ₹1,250 UPI transaction showing a 2,450ms network latency spike and 92% historical user success rate. When I click **Investigate Payment Failure**, our multi-agent loader kicks in: validating inputs, categorizing the failure taxonomy, invoking the Random Forest ML classifier, and building our Next-Best-Action recommendation."

---

### 1:15 – 2:00 | Investigation Result & Explainable AI
"Here is the **Investigation Result**. At the top, PayGuard AI identifies the root cause: **Network Timeout** under the **TEMPORARY** category, explaining in clear plain English what happened. The **Retry Intelligence Card** shows a **78% retry success probability** with **Moderate Confidence**. Most importantly, the **What Should I Do Next?** section advises **'Attempt Immediate Retry'** because historical transient timeouts recover quickly."

---

### 2:00 – 2:30 | Edge Cases & Retry Fatigue
"Now let's load **Scenario 3: Repeated Transaction Failures**. Here, 4 prior retry attempts have already failed. Even if network latency is moderate, PayGuard AI's Recommendation Engine overrides raw prediction to advise **'Do Not Retry Immediately'** to prevent bank rate-limiting."

---

### 2:30 – 3:00 | Model Insights & Engineering Depth
"Finally, let's open the **Model Insights** dashboard. We trained and evaluated Logistic Regression, Random Forest, and Gradient Boosting on 25,000 synthetic payment records. Random Forest achieved the top ROC-AUC of **0.8624**. We strictly prevented data leakage by training only on pre-retry features. Thank you!"
