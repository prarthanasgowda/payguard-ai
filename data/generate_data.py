import os
import random
import uuid
import numpy as np
import pandas as pd
import sys

# Ensure config can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


def generate_synthetic_payments(count=config.SYNTHETIC_DATA_COUNT, seed=config.RANDOM_SEED):
    """
    Generates a realistic synthetic transaction dataset for payment failure investigation.
    Includes meaningful probabilistic relationships between root causes, context, and retry outcomes.
    """
    np.random.seed(seed)
    random.seed(seed)

    currencies = ['INR']
    payment_methods = ['UPI', 'CARD', 'NETBANKING', 'WALLET']
    pm_weights = [0.55, 0.25, 0.12, 0.08]

    merchant_categories = [
        'ECOMMERCE', 'FOOD_DELIVERY', 'RIDE_HAILING', 'TRAVEL', 'UTILITIES', 'SUBSCRIPTION'
    ]
    mc_weights = [0.35, 0.25, 0.15, 0.10, 0.10, 0.05]

    device_types = ['MOBILE_ANDROID', 'MOBILE_IOS', 'DESKTOP_CHROME', 'DESKTOP_SAFARI']
    device_weights = [0.60, 0.25, 0.10, 0.05]

    location_categories = ['DOMESTIC_TIER1', 'DOMESTIC_TIER2', 'INTERNATIONAL']
    loc_weights = [0.65, 0.30, 0.05]

    failure_categories = ['TEMPORARY', 'USER_ACTION_REQUIRED', 'PERSISTENT', 'UNKNOWN']
    cat_weights = [0.45, 0.30, 0.20, 0.05]

    # Map failure categories to specific realistic reasons & bank response codes
    category_reasons = {
        'TEMPORARY': [
            ('NETWORK_TIMEOUT', 'BANK_504_TIMEOUT', 'GATEWAY_TIMEOUT'),
            ('BANK_SERVER_BUSY', 'BANK_503_UNAVAILABLE', 'BANK_DOWN'),
            ('GATEWAY_LATENCY_EXCEEDED', 'GW_504_LATENCY', 'GATEWAY_RESPONSE_TIMEOUT')
        ],
        'USER_ACTION_REQUIRED': [
            ('INCORRECT_PIN_OR_OTP', 'BANK_401_AUTH_FAILED', 'AUTHENTICATION_FAILED'),
            ('EXPIRED_CARD_OR_METHOD', 'BANK_403_METHOD_EXPIRED', 'PAYMENT_METHOD_INVALID'),
            ('2FA_USER_CANCELLED', 'USER_ABORTED', 'CUSTOMER_CANCELLED_AUTH')
        ],
        'PERSISTENT': [
            ('INSUFFICIENT_FUNDS', 'BANK_501_INSUFFICIENT_FUNDS', 'ACCOUNT_BALANCE_LOW'),
            ('TRANSACTION_LIMIT_EXCEEDED', 'BANK_502_LIMIT_EXCEEDED', 'DAILY_LIMIT_REACHED'),
            ('UNSUPPORTED_CARD_TYPE', 'BANK_405_UNSUPPORTED', 'CARD_TYPE_NOT_ALLOWED')
        ],
        'UNKNOWN': [
            ('UNSPECIFIED_BANK_DECLINE', 'BANK_999_UNKNOWN', 'UNHANDLED_EXCEPTION')
        ]
    }

    records = []

    for i in range(count):
        tx_id = f"pay_{uuid.uuid4().hex[:12]}"
        
        # Payment details
        pm = np.random.choice(payment_methods, p=pm_weights)
        mc = np.random.choice(merchant_categories, p=mc_weights)
        
        # Amount logic based on merchant category
        if mc in ['FOOD_DELIVERY', 'RIDE_HAILING']:
            amount = round(float(np.random.gamma(shape=3.0, scale=120.0)), 2)
        elif mc == 'TRAVEL':
            amount = round(float(np.random.gamma(shape=5.0, scale=1200.0)), 2)
        elif mc == 'SUBSCRIPTION':
            amount = round(float(np.random.choice([199, 499, 999, 1499])), 2)
        else:
            amount = round(float(np.random.gamma(shape=2.5, scale=500.0)), 2)
        
        amount = max(10.0, amount)

        tx_hour = int(np.random.choice(range(24), p=[
            0.01, 0.01, 0.01, 0.01, 0.01, 0.02,
            0.03, 0.04, 0.05, 0.06, 0.06, 0.06,
            0.06, 0.06, 0.05, 0.05, 0.06, 0.07,
            0.08, 0.08, 0.05, 0.04, 0.02, 0.01
        ]))
        day_of_week = int(np.random.randint(0, 7))

        # Device & Context
        device = np.random.choice(device_types, p=device_weights)
        location = np.random.choice(location_categories, p=loc_weights)
        tx_freq = round(float(np.random.exponential(scale=5.0) + 1.0), 1)
        time_since_prev = round(float(np.random.exponential(scale=1800.0) + 10.0), 1)

        # Payment History
        prev_success = int(np.random.negative_binomial(n=5, p=0.3))
        prev_failure = int(np.random.negative_binomial(n=1, p=0.5))
        prev_retry = int(np.random.choice([0, 1, 2, 3, 4], p=[0.5, 0.25, 0.15, 0.07, 0.03]))
        
        total_history = prev_success + prev_failure
        hist_success_rate = round(float(prev_success / total_history if total_history > 0 else 0.85), 4)

        # Failure Category & Details
        fail_cat = np.random.choice(failure_categories, p=cat_weights)
        reason_tuple = random.choice(category_reasons[fail_cat])
        fail_reason, bank_code, fail_code = reason_tuple

        # Latency & Network
        if fail_cat == 'TEMPORARY' and 'TIMEOUT' in fail_reason:
            net_latency = round(float(np.random.uniform(850.0, 3500.0)), 1)
            gw_resp_time = round(float(np.random.uniform(1200.0, 4500.0)), 1)
            gw_status = 'TIMEOUT'
        else:
            net_latency = round(float(np.random.gamma(shape=2.0, scale=60.0) + 30.0), 1)
            gw_resp_time = round(float(np.random.gamma(shape=2.0, scale=100.0) + 150.0), 1)
            gw_status = 'DECLINED' if fail_cat != 'UNKNOWN' else 'ERROR'

        # Behavior & Velocity
        tx_velocity = round(float(np.random.poisson(lam=1.5)), 1)
        recent_tx_count = int(np.random.poisson(lam=2.0))
        unusual_indicator = 1 if (tx_velocity > 4.0 or location == 'INTERNATIONAL' or amount > 25000) else 0

        # Target Generation Logic (Probabilistic, zero leakage)
        if fail_cat == 'PERSISTENT':
            # Insufficient funds, limit exceeded, unsupported card rarely recover immediately
            base_prob = 0.03
        elif fail_cat == 'USER_ACTION_REQUIRED':
            # Incorrect PIN/OTP or expired card requires user change; immediate raw retry low prob
            base_prob = 0.18
        elif fail_cat == 'TEMPORARY':
            # Network timeouts or bank server busy have strong retry recovery
            base_prob = 0.78
        else: # UNKNOWN
            base_prob = 0.35

        # Modifiers based on context signals
        if net_latency > 2000.0:
            base_prob -= 0.10
        if hist_success_rate > 0.80:
            base_prob += 0.12
        elif hist_success_rate < 0.40:
            base_prob -= 0.15

        if prev_retry >= 3:
            base_prob -= 0.20

        if unusual_indicator == 1:
            base_prob -= 0.15

        # Clamp probability between 0.01 and 0.95
        prob = max(0.01, min(0.95, base_prob))
        retry_success = 1 if np.random.rand() < prob else 0

        records.append({
            'transaction_id': tx_id,
            'amount': amount,
            'currency': currencies[0],
            'payment_method': pm,
            'merchant_category': mc,
            'transaction_hour': tx_hour,
            'day_of_week': day_of_week,
            'device_type': device,
            'location_category': location,
            'transaction_frequency': tx_freq,
            'time_since_previous_transaction': time_since_prev,
            'previous_success_count': prev_success,
            'previous_failure_count': prev_failure,
            'previous_retry_count': prev_retry,
            'historical_success_rate': hist_success_rate,
            'network_latency': net_latency,
            'gateway_response_time': gw_resp_time,
            'gateway_status': gw_status,
            'bank_response_code': bank_code,
            'failure_category': fail_cat,
            'failure_code': fail_code,
            'failure_reason': fail_reason,
            'transaction_velocity': tx_velocity,
            'recent_transaction_count': recent_tx_count,
            'unusual_transaction_indicator': unusual_indicator,
            'retry_success': retry_success
        })

    df = pd.DataFrame(records)
    df.to_csv(config.DATA_PATH, index=False, encoding='utf-8')
    print(f"[SUCCESS] Synthetic dataset generated with {len(df)} records.")
    return df


if __name__ == '__main__':
    generate_synthetic_payments()
