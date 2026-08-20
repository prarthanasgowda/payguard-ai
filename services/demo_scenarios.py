class DemoScenarioService:
    """
    Provides 5 realistic failure scenarios for the PayGuard AI Demo Center.
    Every scenario runs through the actual agent investigation pipeline dynamically.
    """

    SCENARIOS = [
        {
            'id': 'scenario_1',
            'title': '1. Temporary Network Timeout (UPI)',
            'description': 'Customer payment timed out due to transient bank network congestion.',
            'expected_outcome': 'TEMPORARY / RETRY_NOW or WAIT_AND_RETRY',
            'payload': {
                'amount': 1250.0,
                'currency': 'INR',
                'payment_method': 'UPI',
                'merchant_category': 'FOOD_DELIVERY',
                'device_type': 'MOBILE_ANDROID',
                'location_category': 'DOMESTIC_TIER1',
                'failure_reason': 'NETWORK_TIMEOUT',
                'failure_code': 'GATEWAY_TIMEOUT',
                'bank_response_code': 'BANK_504_TIMEOUT',
                'gateway_status': 'TIMEOUT',
                'network_latency': 2450.0,
                'gateway_response_time': 3800.0,
                'previous_success_count': 12,
                'previous_failure_count': 1,
                'previous_retry_count': 0,
                'historical_success_rate': 0.92,
                'transaction_velocity': 1.2,
                'unusual_transaction_indicator': 0
            }
        },
        {
            'id': 'scenario_2',
            'title': '2. Insufficient Funds (Credit Card)',
            'description': 'Transaction declined due to inadequate account balance or credit limit.',
            'expected_outcome': 'PERSISTENT / TRY_ANOTHER_METHOD',
            'payload': {
                'amount': 15800.0,
                'currency': 'INR',
                'payment_method': 'CARD',
                'merchant_category': 'ECOMMERCE',
                'device_type': 'DESKTOP_CHROME',
                'location_category': 'DOMESTIC_TIER1',
                'failure_reason': 'INSUFFICIENT_FUNDS',
                'failure_code': 'ACCOUNT_BALANCE_LOW',
                'bank_response_code': 'BANK_501_INSUFFICIENT_FUNDS',
                'gateway_status': 'DECLINED',
                'network_latency': 85.0,
                'gateway_response_time': 180.0,
                'previous_success_count': 4,
                'previous_failure_count': 2,
                'previous_retry_count': 0,
                'historical_success_rate': 0.66,
                'transaction_velocity': 0.8,
                'unusual_transaction_indicator': 0
            }
        },
        {
            'id': 'scenario_3',
            'title': '3. Repeated Transaction Failures (Retry Fatigue)',
            'description': 'High velocity payment attempt with 4 prior consecutive retries failed.',
            'expected_outcome': 'HIGH_FATIGUE / DO_NOT_RETRY_IMMEDIATELY',
            'payload': {
                'amount': 4999.0,
                'currency': 'INR',
                'payment_method': 'UPI',
                'merchant_category': 'ECOMMERCE',
                'device_type': 'MOBILE_ANDROID',
                'location_category': 'DOMESTIC_TIER2',
                'failure_reason': 'BANK_SERVER_BUSY',
                'failure_code': 'BANK_DOWN',
                'bank_response_code': 'BANK_503_UNAVAILABLE',
                'gateway_status': 'DECLINED',
                'network_latency': 620.0,
                'gateway_response_time': 950.0,
                'previous_success_count': 1,
                'previous_failure_count': 5,
                'previous_retry_count': 4,
                'historical_success_rate': 0.16,
                'transaction_velocity': 5.8,
                'unusual_transaction_indicator': 1
            }
        },
        {
            'id': 'scenario_4',
            'title': '4. Gateway Timeout (NetBanking)',
            'description': 'High response latency at the payment aggregator gateway level.',
            'expected_outcome': 'TEMPORARY / WAIT_AND_RETRY',
            'payload': {
                'amount': 3200.0,
                'currency': 'INR',
                'payment_method': 'NETBANKING',
                'merchant_category': 'TRAVEL',
                'device_type': 'DESKTOP_SAFARI',
                'location_category': 'DOMESTIC_TIER1',
                'failure_reason': 'GATEWAY_LATENCY_EXCEEDED',
                'failure_code': 'GATEWAY_RESPONSE_TIMEOUT',
                'bank_response_code': 'GW_504_LATENCY',
                'gateway_status': 'TIMEOUT',
                'network_latency': 1850.0,
                'gateway_response_time': 4100.0,
                'previous_success_count': 8,
                'previous_failure_count': 1,
                'previous_retry_count': 1,
                'historical_success_rate': 0.88,
                'transaction_velocity': 1.0,
                'unusual_transaction_indicator': 0
            }
        },
        {
            'id': 'scenario_5',
            'title': '5. Unknown / Insufficient Information',
            'description': 'Generic bank error with missing historical context signals.',
            'expected_outcome': 'UNKNOWN / INSUFFICIENT_INFORMATION',
            'payload': {
                'amount': 750.0,
                'currency': 'INR',
                'payment_method': 'WALLET',
                'merchant_category': 'RIDE_HAILING',
                'device_type': 'MOBILE_IOS',
                'location_category': 'DOMESTIC_TIER1',
                'failure_reason': 'UNSPECIFIED_BANK_DECLINE',
                'failure_code': 'UNHANDLED_EXCEPTION',
                'bank_response_code': 'BANK_999_UNKNOWN',
                'gateway_status': 'ERROR',
                'network_latency': 110.0,
                'gateway_response_time': 210.0,
                'previous_success_count': 0,
                'previous_failure_count': 0,
                'previous_retry_count': 0,
                'historical_success_rate': 0.50,
                'transaction_velocity': 1.0,
                'unusual_transaction_indicator': 0
            }
        }
    ]

    def get_all_scenarios(self) -> list[dict]:
        return self.SCENARIOS

    def get_scenario(self, scenario_id: str) -> dict:
        for sc in self.SCENARIOS:
            if sc['id'] == scenario_id:
                return sc
        return self.SCENARIOS[0]
