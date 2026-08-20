class ExplanationEngine:
    """
    Translates model predictions and feature inputs into explainable, human-friendly factors.
    Identifies top positive factors, negative factors, and the single most influential signal.
    """

    def explain(self, retry_prob: float, tx_data: dict, failure_analysis: dict, context_analysis: dict) -> dict:
        positive_factors = []
        negative_factors = []

        fail_cat = failure_analysis.get('failure_category', 'UNKNOWN')
        hist_rate = float(tx_data.get('historical_success_rate', 0.85))
        prev_retry = int(tx_data.get('previous_retry_count', 0))
        net_latency = float(tx_data.get('network_latency', 120.0))
        gw_resp_time = float(tx_data.get('gateway_response_time', 200.0))
        velocity = float(tx_data.get('transaction_velocity', 1.0))
        unusual = int(tx_data.get('unusual_transaction_indicator', 0))
        amount = float(tx_data.get('amount', 0.0))

        # Failure category attributions
        if fail_cat == 'TEMPORARY':
            positive_factors.append("Failure categorized as TEMPORARY (e.g. transient bank timeout or server load).")
        elif fail_cat == 'PERSISTENT':
            negative_factors.append("Failure categorized as PERSISTENT (e.g. insufficient funds or limit exceeded).")
        elif fail_cat == 'USER_ACTION_REQUIRED':
            negative_factors.append("Failure requires customer input correction (PIN/OTP/Auth issue).")

        # Network & Gateway attributions
        if 'TIMEOUT' in failure_analysis.get('root_cause', ''):
            if net_latency > 1000.0:
                positive_factors.append(f"Network latency timeout ({net_latency:.0f} ms) indicates high likelihood of transient recovery.")
            else:
                negative_factors.append(f"Elevated gateway response delay ({gw_resp_time:.0f} ms).")

        # History attributions
        if hist_rate >= 0.80:
            positive_factors.append(f"Strong historical payment success rate ({hist_rate*100:.0f}%).")
        elif hist_rate < 0.50:
            negative_factors.append(f"Low historical payment success rate ({hist_rate*100:.0f}%).")

        if prev_retry == 0:
            positive_factors.append("Zero previous retry attempts on this transaction.")
        elif prev_retry >= 3:
            negative_factors.append(f"High previous retry count ({prev_retry} attempts already failed).")

        # Risk & Velocity attributions
        if velocity > 4.0:
            negative_factors.append(f"Elevated transaction velocity ({velocity} tx/hr).")
        if unusual == 1:
            negative_factors.append("Unusual transaction pattern flag (amount or location anomaly).")

        # Top influential signal calculation
        top_signal = "Failure Category & Historical Success Rate"
        if fail_cat == 'TEMPORARY':
            top_signal = "Transient Network Timeout Signal"
        elif fail_cat == 'PERSISTENT':
            top_signal = "Persistent Account/Limit Restriction Signal"
        elif net_latency > 1500.0:
            top_signal = f"Network Latency Spike ({net_latency:.0f} ms)"
        elif prev_retry >= 3:
            top_signal = f"Retry Fatigue ({prev_retry} prior attempts)"

        return {
            'positive_factors': positive_factors,
            'negative_factors': negative_factors,
            'most_influential_signal': top_signal,
            'explanation_summary': f"Prediction of {retry_prob*100:.0f}% retry success is primarily driven by {top_signal.lower()}."
        }
