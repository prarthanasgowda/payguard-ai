class ValidationService:
    """
    Validates input payment payloads for the investigation agent.
    Fills reasonable defaults for missing context fields while ensuring critical inputs exist.
    """

    ALLOWED_PAYMENT_METHODS = {'UPI', 'CARD', 'NETBANKING', 'WALLET'}
    ALLOWED_CATEGORIES = {'ECOMMERCE', 'FOOD_DELIVERY', 'RIDE_HAILING', 'TRAVEL', 'UTILITIES', 'SUBSCRIPTION'}

    def validate(self, input_data: dict) -> tuple[dict, bool, list[str]]:
        if not isinstance(input_data, dict):
            return {}, False, ["Input must be a valid JSON object."]

        errors = []
        data = input_data.copy()

        # Amount validation
        amount = data.get('amount')
        if amount is None:
            data['amount'] = 500.0
        else:
            try:
                data['amount'] = float(amount)
                if data['amount'] <= 0:
                    errors.append("Amount must be a positive number.")
            except (ValueError, TypeError):
                errors.append("Amount must be a valid numeric value.")

        # Payment Method
        pm = str(data.get('payment_method', 'UPI')).upper()
        if pm not in self.ALLOWED_PAYMENT_METHODS:
            pm = 'UPI'
        data['payment_method'] = pm

        # Merchant Category
        mc = str(data.get('merchant_category', 'ECOMMERCE')).upper()
        if mc not in self.ALLOWED_CATEGORIES:
            mc = 'ECOMMERCE'
        data['merchant_category'] = mc

        # Failure Reason / Category
        data['currency'] = str(data.get('currency', 'INR'))
        data['failure_reason'] = str(data.get('failure_reason', 'NETWORK_TIMEOUT')).upper()
        data['failure_code'] = str(data.get('failure_code', 'GATEWAY_TIMEOUT'))
        data['bank_response_code'] = str(data.get('bank_response_code', 'BANK_504_TIMEOUT'))
        data['gateway_status'] = str(data.get('gateway_status', 'TIMEOUT')).upper()
        data['failure_category'] = str(data.get('failure_category', 'TEMPORARY')).upper()

        # Numerical Context Defaults
        data['transaction_hour'] = int(data.get('transaction_hour', 14))
        data['day_of_week'] = int(data.get('day_of_week', 2))
        data['device_type'] = str(data.get('device_type', 'MOBILE_ANDROID'))
        data['location_category'] = str(data.get('location_category', 'DOMESTIC_TIER1'))

        data['transaction_frequency'] = float(data.get('transaction_frequency', 3.0))
        data['time_since_previous_transaction'] = float(data.get('time_since_previous_transaction', 600.0))
        data['previous_success_count'] = int(data.get('previous_success_count', 5))
        data['previous_failure_count'] = int(data.get('previous_failure_count', 1))
        data['previous_retry_count'] = int(data.get('previous_retry_count', 0))

        tot_hist = data['previous_success_count'] + data['previous_failure_count']
        data['historical_success_rate'] = float(data.get('historical_success_rate',
            round(data['previous_success_count'] / tot_hist, 4) if tot_hist > 0 else 0.85
        ))

        data['network_latency'] = float(data.get('network_latency', 120.0))
        data['gateway_response_time'] = float(data.get('gateway_response_time', 250.0))
        data['transaction_velocity'] = float(data.get('transaction_velocity', 1.0))
        data['recent_transaction_count'] = int(data.get('recent_transaction_count', 2))
        data['unusual_transaction_indicator'] = int(data.get('unusual_transaction_indicator', 0))

        is_valid = len(errors) == 0
        return data, is_valid, errors
