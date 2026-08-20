# PayGuard AI - Agent & Decision Flow Design

## Agent Architecture

PayGuard AI is designed as a modular multi-agent workflow where distinct modules handle domain-specific responsibilities rather than embedding all logic in a monolithic script.

```
START
  ↓
Validate transaction
  ↓
Is enough information available?
  ├── NO → Explain missing information / Return INSUFFICIENT_INFORMATION
  └── YES
        ↓
Analyze failure (FailureAnalyzer)
        ↓
Analyze historical context (ContextAnalyzer)
        ↓
Run retry prediction (PredictionService / Random Forest)
        ↓
Calculate confidence (UncertaintyLayer)
        ↓
Generate explanation (ExplanationEngine)
        ↓
Select recommendation (RecommendationEngine)
        ↓
Return structured result
```

---

## Next-Best-Action Decision Matrix

| Recommendation Code | Trigger Condition | Recommended Action |
| :--- | :--- | :--- |
| **RETRY_NOW** | `TEMPORARY` category, retry prob ≥ 70%, retries ≤ 1 | Attempt immediate payment retry |
| **WAIT_AND_RETRY** | `TEMPORARY` category, latency > 1500ms or moderate probability | Pause 60 seconds before retrying |
| **TRY_ANOTHER_METHOD** | `PERSISTENT` category (e.g., Insufficient Funds) | Switch to alternative payment method (Card/UPI) |
| **CHECK_PAYMENT_DETAILS** | `USER_ACTION_REQUIRED` (Incorrect PIN/OTP/Auth) | Update PIN/OTP or card credentials |
| **DO_NOT_RETRY_IMMEDIATELY** | Prior retry attempts ≥ 3 | Pause retries to prevent account throttling |
| **INSUFFICIENT_INFORMATION** | Unknown failure category or low confidence | Verify status with support/bank portal |
