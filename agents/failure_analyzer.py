class FailureAnalyzer:
    """
    Analyzes payment failure signals, error codes, and gateway/bank responses.
    Categorizes root causes into TEMPORARY, USER_ACTION_REQUIRED, PERSISTENT, or UNKNOWN.
    Handles ambiguous or low-information edge cases gracefully.
    """

    TEMPORARY_REASONS = {
        'NETWORK_TIMEOUT': 'Network communication timed out between gateway and issuing bank.',
        'BANK_SERVER_BUSY': 'Issuing bank server experienced temporary high load/unavailability.',
        'GATEWAY_LATENCY_EXCEEDED': 'Payment gateway response time exceeded acceptable threshold.'
    }

    USER_ACTION_REASONS = {
        'INCORRECT_PIN_OR_OTP': 'Incorrect PIN, OTP, or credentials entered by customer.',
        'EXPIRED_CARD_OR_METHOD': 'Payment instrument (card/VPA) has expired or is invalid.',
        '2FA_USER_CANCELLED': 'Two-factor authentication session was cancelled by customer.'
    }

    PERSISTENT_REASONS = {
        'INSUFFICIENT_FUNDS': 'Customer account lacks adequate balance to complete transaction.',
        'TRANSACTION_LIMIT_EXCEEDED': 'Transaction amount exceeds daily or single-transaction limit.',
        'UNSUPPORTED_CARD_TYPE': 'Payment method or card network is not permitted for this transaction.'
    }

    def analyze(self, failure_reason: str, failure_code: str = None, bank_code: str = None, gateway_status: str = None) -> dict:
        reason_upper = (failure_reason or '').upper()
        code_upper = (failure_code or '').upper()
        bank_upper = (bank_code or '').upper()

        # Edge case: Insufficient or unknown information
        if not failure_reason or failure_reason.upper() in ['UNKNOWN', 'NONE', '', 'UNSPECIFIED']:
            return {
                'failure_category': 'UNKNOWN',
                'root_cause': 'Unknown or Unspecified Error',
                'human_explanation': 'The available information is insufficient to determine a reliable root cause.',
                'is_transient': False,
                'certainty': 'LOW'
            }

        # Check Temporary
        for key, exp in self.TEMPORARY_REASONS.items():
            if key in reason_upper or key in code_upper or 'TIMEOUT' in bank_upper or '504' in bank_upper or '503' in bank_upper:
                return {
                    'failure_category': 'TEMPORARY',
                    'root_cause': key,
                    'human_explanation': exp,
                    'is_transient': True,
                    'certainty': 'HIGH'
                }

        # Check User Action Required
        for key, exp in self.USER_ACTION_REASONS.items():
            if key in reason_upper or key in code_upper or '401' in bank_upper or '403' in bank_upper or 'AUTH' in bank_upper:
                return {
                    'failure_category': 'USER_ACTION_REQUIRED',
                    'root_cause': key,
                    'human_explanation': exp,
                    'is_transient': False,
                    'certainty': 'HIGH'
                }

        # Check Persistent
        for key, exp in self.PERSISTENT_REASONS.items():
            if key in reason_upper or key in code_upper or '501' in bank_upper or '502' in bank_upper or 'LIMIT' in bank_upper or 'FUNDS' in bank_upper:
                return {
                    'failure_category': 'PERSISTENT',
                    'root_cause': key,
                    'human_explanation': exp,
                    'is_transient': False,
                    'certainty': 'HIGH'
                }

        # Fallback to UNKNOWN if unknown code pattern
        return {
            'failure_category': 'UNKNOWN',
            'root_cause': failure_reason,
            'human_explanation': f"Unrecognized failure condition '{failure_reason}'. System evidence is inconclusive.",
            'is_transient': False,
            'certainty': 'MODERATE'
        }
