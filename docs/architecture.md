# PayGuard AI - Architecture Documentation

## Overview

PayGuard AI is designed as a modular, multi-agent fintech system for payment failure investigation, root-cause classification, explainable prediction, and next-best-action decisioning.

```mermaid
flowchart TD
    A[Payment Failure Payload] --> B[Validation Service]
    B --> C[Payment Investigation Agent]
    
    subgraph Modular Agent Core
        C --> D[Failure Analyzer]
        C --> E[Context Analyzer]
        C --> F[Prediction Service]
        
        D --> G[Uncertainty & Confidence Layer]
        E --> G
        F --> G
        
        G --> H[Explanation Engine]
        G --> I[Recommendation Engine]
    end
    
    H --> J[Structured Result]
    I --> J
    J --> K[(SQLite History DB)]
    J --> L[Fintech Web UI]
```

---

## Core Components

### 1. Payment Investigation Agent (`agents/payment_agent.py`)
- Master coordinator orchestrating end-to-end analysis.
- Guarantees strict component modularity and failure isolation.

### 2. Failure Analysis Module (`agents/failure_analyzer.py`)
- Categorizes failure root causes into `TEMPORARY`, `USER_ACTION_REQUIRED`, `PERSISTENT`, or `UNKNOWN`.
- Maps technical bank codes (`BANK_504_TIMEOUT`, `BANK_501_INSUFFICIENT_FUNDS`) to human-friendly explanations.

### 3. Context Analyzer (`agents/context_analyzer.py`)
- Evaluates historical user payment frequency, historical success rate, velocity spikes, and network latency thresholds.

### 4. ML Prediction Service (`services/prediction_service.py`)
- Executes inference using the trained Random Forest pipeline.
- Strictly excludes post-retry outcomes from feature space to prevent data leakage.

### 5. Uncertainty & Confidence Layer (`agents/uncertainty_layer.py`)
- Evaluates model confidence based on probability margin from 0.50 threshold, data completeness, and context history.

### 6. Explanation Engine (`agents/explanation_engine.py`)
- Identifies positive factors (+), negative factors (−), and the single most influential signal.

### 7. Recommendation Engine (`agents/recommendation_engine.py`)
- Maps signals to Next-Best-Action recommendations (`RETRY_NOW`, `WAIT_AND_RETRY`, `TRY_ANOTHER_METHOD`, `CHECK_PAYMENT_DETAILS`, `DO_NOT_RETRY_IMMEDIATELY`, `INSUFFICIENT_INFORMATION`).
