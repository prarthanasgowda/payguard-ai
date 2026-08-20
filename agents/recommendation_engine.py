class RecommendationEngine:
    """
    Next-Best-Action Decision Engine for payment failures.
    Determines actionable next steps beyond simple prediction scores.
    """

    RECOMMENDATION_TYPES = [
        'RETRY_NOW',
        'WAIT_AND_RETRY',
        'TRY_ANOTHER_METHOD',
        'CHECK_PAYMENT_DETAILS',
        'DO_NOT_RETRY_IMMEDIATELY',
        'INSUFFICIENT_INFORMATION'
    ]

    def recommend(self, retry_prob: float, failure_analysis: dict, context_analysis: dict, uncertainty: dict, tx_data: dict) -> dict:
        fail_cat = failure_analysis.get('failure_category', 'UNKNOWN')
        root_cause = failure_analysis.get('root_cause', '')
        prev_retry = int(tx_data.get('previous_retry_count', 0))
        payment_method = tx_data.get('payment_method', 'UPI')
        is_uncertain = uncertainty.get('is_uncertain', False)

        # Case 1: Low confidence or insufficient info
        if fail_cat == 'UNKNOWN' or is_uncertain:
            return {
                'recommendation_code': 'INSUFFICIENT_INFORMATION',
                'title': 'Insufficient Information',
                'action_label': 'Verify Transaction Status with Support',
                'reasoning': 'The available system signals are insufficient to determine a reliable retry outcome. Checking account balance or merchant portal status is recommended.',
                'alternative_action': 'Try paying via an alternative payment method if urgency requires.',
                'color': 'warning'
            }

        # Case 2: Repeated failure fatigue
        if prev_retry >= 3:
            return {
                'recommendation_code': 'DO_NOT_RETRY_IMMEDIATELY',
                'title': 'Do Not Retry Immediately',
                'action_label': 'Pause Retries & Use Alternative Method',
                'reasoning': f"Multiple retry attempts ({prev_retry}) have already failed. Continued immediate retries risk temporary account or gateway throttling.",
                'alternative_action': f"Switch to a different payment method such as {'CARD' if payment_method == 'UPI' else 'UPI'}.",
                'color': 'danger'
            }

        # Case 3: User Action Required (PIN, OTP, Auth, Expired)
        if fail_cat == 'USER_ACTION_REQUIRED':
            return {
                'recommendation_code': 'CHECK_PAYMENT_DETAILS',
                'title': 'Check Payment Information',
                'action_label': 'Re-enter PIN/OTP or Update Card Details',
                'reasoning': f"The failure is caused by an authentication or credential issue ({root_cause}). Retrying with unchanged inputs will result in repeated declines.",
                'alternative_action': 'Select another valid card or payment method if card is expired.',
                'color': 'info'
            }

        # Case 4: Persistent failure (Insufficient Funds, Limit Exceeded)
        if fail_cat == 'PERSISTENT':
            return {
                'recommendation_code': 'TRY_ANOTHER_METHOD',
                'title': 'Try Another Payment Method',
                'action_label': f"Use Different Card or Payment Option",
                'reasoning': f"The failure stems from a persistent account condition ({root_cause}). Immediate retry on the same account is unlikely to succeed.",
                'alternative_action': f"Switch from {payment_method} to Net Banking or another credit/debit card.",
                'color': 'danger'
            }

        # Case 5: Temporary / Transient Timeout
        if fail_cat == 'TEMPORARY':
            if retry_prob >= 0.70 and prev_retry <= 1:
                return {
                    'recommendation_code': 'RETRY_NOW',
                    'title': 'Retry Payment Now',
                    'action_label': 'Attempt Immediate Retry',
                    'reasoning': f"The failure was caused by a transient bank/network timeout. Model estimates a {retry_prob*100:.0f}% success probability on retry.",
                    'alternative_action': 'If retry fails again, wait 60 seconds before a second attempt.',
                    'color': 'success'
                }
            else:
                return {
                    'recommendation_code': 'WAIT_AND_RETRY',
                    'title': 'Wait Brief Briefly and Retry',
                    'action_label': 'Wait 60 Seconds Before Retrying',
                    'reasoning': f"The failure appears temporary, but gateway latency is elevated. Waiting briefly permits bank server connection recovery.",
                    'alternative_action': 'Try another payment method if merchant order expiration is imminent.',
                    'color': 'warning'
                }

        # Fallback
        return {
            'recommendation_code': 'WAIT_AND_RETRY',
            'title': 'Wait and Retry',
            'action_label': 'Wait 60 Seconds and Retry',
            'reasoning': 'The transaction context suggests a temporary issue. A brief pause before retrying is recommended.',
            'alternative_action': 'Use an alternate payment method if necessary.',
            'color': 'warning'
        }
