import pytest
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.payment_agent import PaymentAgent


def test_payment_agent_end_to_end_flow():
    agent = PaymentAgent()
    payload = {
        'amount': 1250.0,
        'currency': 'INR',
        'payment_method': 'UPI',
        'merchant_category': 'FOOD_DELIVERY',
        'failure_reason': 'NETWORK_TIMEOUT',
        'network_latency': 2400.0,
        'previous_success_count': 10,
        'previous_failure_count': 1,
        'previous_retry_count': 0,
        'historical_success_rate': 0.90
    }

    result = agent.investigate(payload)
    assert result['status'] == 'SUCCESS'
    assert 'investigation_id' in result
    assert result['failure_category'] == 'TEMPORARY'
    assert isinstance(result['retry_probability'], float)
    assert 'recommendation' in result
    assert 'positive_factors' in result
    assert 'negative_factors' in result
    assert 'most_influential_signal' in result


def test_agent_invalid_input_graceful_handling():
    agent = PaymentAgent()
    result = agent.investigate({'amount': -500})
    assert result['status'] == 'INVALID_INPUT'
    assert result['retry_probability'] == 0.0
    assert result['recommendation']['recommendation_code'] == 'INSUFFICIENT_INFORMATION'
