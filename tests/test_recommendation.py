import pytest
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.recommendation_engine import RecommendationEngine


def test_temporary_failure_retry_now_recommendation():
    engine = RecommendationEngine()
    failure_analysis = {'failure_category': 'TEMPORARY', 'root_cause': 'NETWORK_TIMEOUT'}
    context_analysis = {'risk_level': 'LOW'}
    uncertainty = {'is_uncertain': False}
    tx_data = {'previous_retry_count': 0, 'payment_method': 'UPI'}

    rec = engine.recommend(0.78, failure_analysis, context_analysis, uncertainty, tx_data)
    assert rec['recommendation_code'] == 'RETRY_NOW'
    assert rec['color'] == 'success'


def test_persistent_failure_try_another_method():
    engine = RecommendationEngine()
    failure_analysis = {'failure_category': 'PERSISTENT', 'root_cause': 'INSUFFICIENT_FUNDS'}
    context_analysis = {'risk_level': 'HIGH'}
    uncertainty = {'is_uncertain': False}
    tx_data = {'previous_retry_count': 0, 'payment_method': 'CARD'}

    rec = engine.recommend(0.04, failure_analysis, context_analysis, uncertainty, tx_data)
    assert rec['recommendation_code'] == 'TRY_ANOTHER_METHOD'
    assert rec['color'] == 'danger'


def test_retry_fatigue_do_not_retry_immediately():
    engine = RecommendationEngine()
    failure_analysis = {'failure_category': 'TEMPORARY', 'root_cause': 'BANK_SERVER_BUSY'}
    context_analysis = {'risk_level': 'HIGH'}
    uncertainty = {'is_uncertain': False}
    tx_data = {'previous_retry_count': 4, 'payment_method': 'UPI'}

    rec = engine.recommend(0.45, failure_analysis, context_analysis, uncertainty, tx_data)
    assert rec['recommendation_code'] == 'DO_NOT_RETRY_IMMEDIATELY'
    assert rec['color'] == 'danger'


def test_insufficient_information_fallback():
    engine = RecommendationEngine()
    failure_analysis = {'failure_category': 'UNKNOWN', 'root_cause': 'UNSPECIFIED'}
    context_analysis = {'risk_level': 'MODERATE'}
    uncertainty = {'is_uncertain': True}
    tx_data = {'previous_retry_count': 0}

    rec = engine.recommend(0.50, failure_analysis, context_analysis, uncertainty, tx_data)
    assert rec['recommendation_code'] == 'INSUFFICIENT_INFORMATION'
    assert rec['color'] == 'warning'
