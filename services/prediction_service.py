import os
import joblib
import pandas as pd
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class PredictionService:
    """
    Loads trained machine learning pipeline and preprocessor.
    Transforms raw input dictionaries into aligned pandas DataFrames for inference.
    """

    def __init__(self):
        self.pipeline = None
        self._load_artifacts()

    def _load_artifacts(self):
        if os.path.exists(config.MODEL_PATH):
            try:
                self.pipeline = joblib.load(config.MODEL_PATH)
            except Exception as e:
                print(f"[WARNING] Could not load model pipeline: {e}")

    def predict_probability(self, tx_data: dict) -> tuple[float, int]:
        if self.pipeline is None:
            self._load_artifacts()

        if self.pipeline is None:
            # Fallback heuristic if model artifact is missing
            fail_cat = tx_data.get('failure_category', 'TEMPORARY')
            if fail_cat == 'TEMPORARY':
                return 0.75, 1
            elif fail_cat == 'PERSISTENT':
                return 0.05, 0
            elif fail_cat == 'USER_ACTION_REQUIRED':
                return 0.20, 0
            else:
                return 0.35, 0

        # Exact feature ordering expected by train.py
        feature_cols = [
            'payment_method',
            'merchant_category',
            'device_type',
            'location_category',
            'failure_category',
            'failure_reason',
            'gateway_status',
            'amount',
            'transaction_hour',
            'day_of_week',
            'transaction_frequency',
            'time_since_previous_transaction',
            'previous_success_count',
            'previous_failure_count',
            'previous_retry_count',
            'historical_success_rate',
            'network_latency',
            'gateway_response_time',
            'transaction_velocity',
            'recent_transaction_count',
            'unusual_transaction_indicator'
        ]

        row = {col: [tx_data.get(col, 0)] for col in feature_cols}
        df_row = pd.DataFrame(row)

        try:
            prob = float(self.pipeline.predict_proba(df_row)[0, 1])
            pred_class = int(prob >= 0.50)
            return prob, pred_class
        except Exception as e:
            print(f"[ERROR] Inference failed: {e}")
            return 0.50, 0
