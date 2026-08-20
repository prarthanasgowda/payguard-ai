import pytest
import os
import pandas as pd
import json
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from services.prediction_service import PredictionService


def test_model_artifact_loading_and_inference():
    service = PredictionService()
    test_payload = {
        'payment_method': 'UPI',
        'merchant_category': 'ECOMMERCE',
        'device_type': 'MOBILE_ANDROID',
        'location_category': 'DOMESTIC_TIER1',
        'failure_category': 'TEMPORARY',
        'failure_reason': 'NETWORK_TIMEOUT',
        'gateway_status': 'TIMEOUT',
        'amount': 1000.0,
        'transaction_hour': 14,
        'day_of_week': 2,
        'transaction_frequency': 2.0,
        'time_since_previous_transaction': 300.0,
        'previous_success_count': 10,
        'previous_failure_count': 1,
        'previous_retry_count': 0,
        'historical_success_rate': 0.90,
        'network_latency': 2200.0,
        'gateway_response_time': 3500.0,
        'transaction_velocity': 1.0,
        'recent_transaction_count': 1,
        'unusual_transaction_indicator': 0
    }

    prob, pred_class = service.predict_probability(test_payload)
    assert isinstance(prob, float)
    assert 0.0 <= prob <= 1.0
    assert pred_class in (0, 1)


def test_data_leakage_safeguard():
    """
    Verifies that metrics JSON and trained model feature columns exclude post-retry outcomes.
    """
    assert os.path.exists(config.METRICS_PATH)
    with open(config.METRICS_PATH, 'r') as f:
        metrics = json.load(f)
    
    feature_names = metrics.get('feature_names', [])
    assert 'retry_success' not in feature_names, "Data Leakage Violation: Target column 'retry_success' found in feature set!"
