import pytest
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.validation_service import ValidationService


def test_valid_input_sanitization():
    validator = ValidationService()
    payload = {
        'amount': 1500.0,
        'payment_method': 'upi',
        'merchant_category': 'ecommerce',
        'failure_reason': 'NETWORK_TIMEOUT'
    }
    data, is_valid, errors = validator.validate(payload)
    assert is_valid is True
    assert len(errors) == 0
    assert data['payment_method'] == 'UPI'
    assert data['merchant_category'] == 'ECOMMERCE'
    assert data['amount'] == 1500.0
    assert 'transaction_hour' in data


def test_invalid_negative_amount():
    validator = ValidationService()
    payload = {
        'amount': -250.0,
        'payment_method': 'UPI'
    }
    data, is_valid, errors = validator.validate(payload)
    assert is_valid is False
    assert "Amount must be a positive number." in errors


def test_empty_input_handling():
    validator = ValidationService()
    data, is_valid, errors = validator.validate({})
    assert is_valid is True
    assert data['amount'] == 500.0
    assert data['payment_method'] == 'UPI'
