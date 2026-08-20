import os
import sys
import uuid
import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.failure_analyzer import FailureAnalyzer
from agents.context_analyzer import ContextAnalyzer
from agents.explanation_engine import ExplanationEngine
from agents.recommendation_engine import RecommendationEngine
from agents.uncertainty_layer import UncertaintyLayer
from services.prediction_service import PredictionService
from services.validation_service import ValidationService


class PaymentAgent:
    """
    Master Payment Investigation Agent.
    Orchestrates input validation, root cause failure analysis, historical context evaluation,
    ML probability prediction, uncertainty estimation, explainable factors, and next-best-action decision.
    """

    def __init__(self):
        self.validator = ValidationService()
        self.failure_analyzer = FailureAnalyzer()
        self.context_analyzer = ContextAnalyzer()
        self.prediction_service = PredictionService()
        self.uncertainty_layer = UncertaintyLayer()
        self.explanation_engine = ExplanationEngine()
        self.recommendation_engine = RecommendationEngine()

    def investigate(self, input_data: dict) -> dict:
        """
        Runs the end-to-end payment failure investigation workflow.
        Returns a structured result containing predictions, explanations, and recommendations.
        """
        investigation_id = f"inv_{uuid.uuid4().hex[:10]}"
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

        # Step 1: Input Validation
        valid_data, is_valid, validation_errors = self.validator.validate(input_data)
        if not is_valid:
            return {
                'investigation_id': investigation_id,
                'timestamp': timestamp,
                'status': 'INVALID_INPUT',
                'validation_errors': validation_errors,
                'failure_status': 'FAILED',
                'root_cause': 'Input Validation Error',
                'failure_category': 'UNKNOWN',
                'explanation': f"Invalid or missing transaction fields: {', '.join(validation_errors)}",
                'retry_probability': 0.0,
                'prediction_label': 'RETRY_UNLIKELY',
                'confidence_level': 'Low',
                'confidence_explanation': 'Validation failure prevents ML inference.',
                'positive_factors': [],
                'negative_factors': ['Missing or invalid transaction payload.'],
                'most_influential_signal': 'Input Validation Gate',
                'recommendation': {
                    'recommendation_code': 'INSUFFICIENT_INFORMATION',
                    'title': 'Provide Valid Transaction Data',
                    'action_label': 'Check Payload Requirements',
                    'reasoning': 'Required payment fields were missing or malformed.',
                    'alternative_action': 'Re-submit payment payload with valid values.',
                    'color': 'warning'
                }
            }

        # Step 2: Failure Analysis Module
        failure_analysis = self.failure_analyzer.analyze(
            failure_reason=valid_data.get('failure_reason'),
            failure_code=valid_data.get('failure_code'),
            bank_code=valid_data.get('bank_response_code'),
            gateway_status=valid_data.get('gateway_status')
        )

        # Step 3: Context Analyzer
        context_analysis = self.context_analyzer.analyze(valid_data)

        # Step 4: ML Prediction Service
        retry_prob, pred_class = self.prediction_service.predict_probability(valid_data)

        # Step 5: Uncertainty & Confidence Layer
        uncertainty = self.uncertainty_layer.evaluate_confidence(
            retry_prob=retry_prob,
            failure_analysis=failure_analysis,
            context_analysis=context_analysis,
            tx_data=valid_data
        )

        # Step 6: Explanation Engine
        explanation = self.explanation_engine.explain(
            retry_prob=retry_prob,
            tx_data=valid_data,
            failure_analysis=failure_analysis,
            context_analysis=context_analysis
        )

        # Step 7: Recommendation Engine (Next-Best-Action)
        recommendation = self.recommendation_engine.recommend(
            retry_prob=retry_prob,
            failure_analysis=failure_analysis,
            context_analysis=context_analysis,
            uncertainty=uncertainty,
            tx_data=valid_data
        )

        return {
            'investigation_id': investigation_id,
            'timestamp': timestamp,
            'status': 'SUCCESS',
            'transaction': valid_data,
            'failure_status': 'FAILED',
            'root_cause': failure_analysis['root_cause'],
            'failure_category': failure_analysis['failure_category'],
            'human_explanation': failure_analysis['human_explanation'],
            'retry_probability': round(retry_prob, 4),
            'retry_probability_percentage': round(retry_prob * 100, 1),
            'prediction_label': 'RETRY_LIKELY' if retry_prob >= 0.50 else 'RETRY_UNLIKELY',
            'confidence_level': uncertainty['confidence_level'],
            'confidence_score': uncertainty['confidence_score'],
            'confidence_explanation': uncertainty['confidence_explanation'],
            'positive_factors': explanation['positive_factors'],
            'negative_factors': explanation['negative_factors'],
            'most_influential_signal': explanation['most_influential_signal'],
            'explanation_summary': explanation['explanation_summary'],
            'recommendation': recommendation,
            'context_signals': context_analysis['context_signals'],
            'risk_level': context_analysis['risk_level']
        }
