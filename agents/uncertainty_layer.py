class UncertaintyLayer:
    """
    Evaluates system confidence in ML retry predictions and failure root-cause analysis.
    Determines whether the system should give a strong or cautious recommendation.
    """

    def evaluate_confidence(self, retry_prob: float, failure_analysis: dict, context_analysis: dict, tx_data: dict) -> dict:
        # Distance from classification threshold (0.50)
        prob_margin = abs(retry_prob - 0.50)
        
        fail_cat = failure_analysis.get('failure_category', 'UNKNOWN')
        total_history = int(tx_data.get('previous_success_count', 0)) + int(tx_data.get('previous_failure_count', 0))

        confidence_score = 0.50 # Base

        # High margin (e.g. 0.85 or 0.10 probability) increases confidence
        confidence_score += prob_margin * 0.8

        # Failure category certainty
        if fail_cat in ['TEMPORARY', 'PERSISTENT', 'USER_ACTION_REQUIRED']:
            confidence_score += 0.15
        elif fail_cat == 'UNKNOWN':
            confidence_score -= 0.30

        # Historical data volume
        if total_history >= 5:
            confidence_score += 0.10
        elif total_history == 0:
            confidence_score -= 0.15

        confidence_score = max(0.10, min(0.98, confidence_score))

        if confidence_score >= 0.70:
            confidence_level = 'High'
            explanation = "High confidence based on strong model probability margin, explicit failure categorization, and historical context evidence."
        elif confidence_score >= 0.45:
            confidence_level = 'Moderate'
            explanation = "This is a model-generated estimate based on available transaction context and synthetic historical data."
        else:
            confidence_level = 'Low'
            explanation = "The model is uncertain because there is insufficient historical evidence or ambiguous failure signals for this transaction type."

        return {
            'confidence_level': confidence_level,
            'confidence_score': round(confidence_score, 2),
            'confidence_explanation': explanation,
            'is_uncertain': confidence_level == 'Low'
        }
