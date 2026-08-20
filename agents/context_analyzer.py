class ContextAnalyzer:
    """
    Evaluates historical payment behavior, transaction velocity, risk factors,
    and gateway performance signals.
    """

    def analyze(self, tx_data: dict) -> dict:
        hist_rate = float(tx_data.get('historical_success_rate', 0.85))
        prev_retry = int(tx_data.get('previous_retry_count', 0))
        prev_success = int(tx_data.get('previous_success_count', 0))
        prev_failure = int(tx_data.get('previous_failure_count', 0))
        velocity = float(tx_data.get('transaction_velocity', 1.0))
        net_latency = float(tx_data.get('network_latency', 120.0))
        unusual = int(tx_data.get('unusual_transaction_indicator', 0))

        signals = []
        risk_score = 0.0

        # Historical reliability signal
        if hist_rate >= 0.80 and prev_success >= 3:
            signals.append("Strong payment history with high past success rate.")
        elif hist_rate < 0.50:
            signals.append("Elevated past failure rate observed for this transaction context.")
            risk_score += 0.25

        # Retry fatigue signal
        if prev_retry == 0:
            signals.append("First payment attempt for this transaction context.")
        elif prev_retry >= 3:
            signals.append(f"Multiple recent retry attempts ({prev_retry}) recorded without success.")
            risk_score += 0.35

        # Velocity & Security signal
        if velocity > 4.0:
            signals.append(f"High transaction velocity detected ({velocity} tx/hr).")
            risk_score += 0.20

        if unusual == 1:
            signals.append("Unusual transaction indicator flagged (high amount, international, or rapid frequency).")
            risk_score += 0.20

        # Network latency signal
        if net_latency > 1500.0:
            signals.append(f"High network latency measured ({net_latency:.0f} ms).")
        else:
            signals.append(f"Normal network latency ({net_latency:.0f} ms).")

        risk_level = 'LOW'
        if risk_score >= 0.40:
            risk_level = 'HIGH'
        elif risk_score >= 0.20:
            risk_level = 'MODERATE'

        return {
            'context_signals': signals,
            'risk_score': round(risk_score, 2),
            'risk_level': risk_level,
            'historical_reliability': 'HIGH' if hist_rate >= 0.80 else ('MODERATE' if hist_rate >= 0.50 else 'LOW'),
            'retry_fatigue': prev_retry >= 3
        }
