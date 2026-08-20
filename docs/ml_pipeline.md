# PayGuard AI - Machine Learning Pipeline Documentation

## 1. Synthetic Dataset Generation (`data/generate_data.py`)

- **Sample Size**: 25,000 payment failure records.
- **Features Included**:
  - `transaction_id`, `amount`, `currency`, `payment_method`, `merchant_category`, `transaction_hour`, `day_of_week`
  - `device_type`, `location_category`, `transaction_frequency`, `time_since_previous_transaction`
  - `previous_success_count`, `previous_failure_count`, `previous_retry_count`, `historical_success_rate`
  - `network_latency`, `gateway_response_time`, `gateway_status`, `bank_response_code`
  - `failure_category`, `failure_code`, `failure_reason`
  - `transaction_velocity`, `recent_transaction_count`, `unusual_transaction_indicator`
- **Target**: `retry_success` (1 = retry succeeded, 0 = retry failed).

---

## 2. Zero Data Leakage Safeguard

To ensure genuine ML integrity:
- **Pre-Retry Features Only**: Model features consist solely of signals observable at the moment of payment failure (network latency, pre-existing historical success rate, initial failure code).
- **Post-Retry Outcome Isolated**: Information about whether the retry actually succeeded is strictly reserved as the target label (`retry_success`).

---

## 3. Model Comparison & Empirical Selection

Evaluated on 5,000 held-out test samples (80/20 train/test split):

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Logistic Regression** | 80.56% | 0.8120 | 0.7774 | 0.7943 | 0.8622 |
| **Random Forest (Selected)** | **80.64%** | **0.8135** | **0.7778** | **0.7953** | **0.8624** |
| **Gradient Boosting** | 80.34% | 0.8123 | 0.7695 | 0.7903 | 0.8617 |

### Selection Evidence
Random Forest Classifier was selected as the production model because it achieved the highest ROC-AUC (0.8624) and F1-score (0.7953) while maintaining fast inference times (< 2ms) without overfitting.
