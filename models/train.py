import os
import json
import joblib
import numpy as np
import pandas as pd
import sys

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


def train_and_evaluate_models():
    """
    Trains and compares multiple machine learning classification models on synthetic payment data.
    Ensures zero data leakage by excluding post-retry outcomes from feature space.
    Saves the best performing model, preprocessing pipeline, and detailed evaluation metrics.
    """
    if not os.path.exists(config.DATA_PATH):
        from data.generate_data import generate_synthetic_payments
        generate_synthetic_payments()

    df = pd.read_csv(config.DATA_PATH)

    # STRICT DATA LEAKAGE PREVENTION:
    # Target variable: 'retry_success' (outcome after retry)
    # Features: strictly limited to pre-retry transaction and context signals
    categorical_features = [
        'payment_method',
        'merchant_category',
        'device_type',
        'location_category',
        'failure_category',
        'failure_reason',
        'gateway_status'
    ]

    numeric_features = [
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

    feature_cols = categorical_features + numeric_features
    X = df[feature_cols]
    y = df['retry_success']

    # 80/20 train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=config.RANDOM_SEED, stratify=y
    )

    # Define Preprocessor
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features)
        ]
    )

    # Models to compare
    models = {
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=config.RANDOM_SEED),
        'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=12, random_state=config.RANDOM_SEED, n_jobs=-1),
        'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=6, random_state=config.RANDOM_SEED)
    }

    metrics_summary = {}
    best_model_name = None
    best_roc_auc = -1.0
    best_pipeline = None

    print("[ML TRAIN] Preprocessing features and evaluating candidate models...")

    for name, model in models.items():
        pipeline = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('classifier', model)
        ])

        pipeline.fit(X_train, y_train)

        y_pred = pipeline.predict(X_test)
        y_prob = pipeline.predict_proba(X_test)[:, 1]

        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred))
        rec = float(recall_score(y_test, y_pred))
        f1 = float(f1_score(y_test, y_pred))
        auc = float(roc_auc_score(y_test, y_prob))
        cm = confusion_matrix(y_test, y_pred).tolist()

        metrics_summary[name] = {
            'accuracy': round(acc, 4),
            'precision': round(prec, 4),
            'recall': round(rec, 4),
            'f1_score': round(f1, 4),
            'roc_auc': round(auc, 4),
            'confusion_matrix': cm
        }

        print(f" -> {name}: ROC-AUC={auc:.4f}, F1={f1:.4f}, Accuracy={acc:.4f}")

        if auc > best_roc_auc:
            best_roc_auc = auc
            best_model_name = name
            best_pipeline = pipeline

    print(f"\n[SELECTED MODEL] '{best_model_name}' selected based on highest ROC-AUC ({best_roc_auc:.4f}).")

    # Fit preprocessor separately for explainability step
    preprocessor.fit(X_train)
    
    # Feature importance extraction for best model
    classifier = best_pipeline.named_steps['classifier']
    cat_feature_names = preprocessor.named_transformers_['cat'].get_feature_names_out(categorical_features).tolist()
    all_feature_names = numeric_features + cat_feature_names

    if hasattr(classifier, 'feature_importances_'):
        importances = classifier.feature_importances_
    elif hasattr(classifier, 'coef_'):
        importances = np.abs(classifier.coef_[0])
    else:
        importances = np.zeros(len(all_feature_names))

    feature_imp_list = sorted(
        [{'feature': name, 'importance': round(float(imp), 5)}
         for name, imp in zip(all_feature_names, importances)],
        key=lambda x: x['importance'],
        reverse=True
    )[:20] # Top 20

    # Save artifacts
    joblib.dump(best_pipeline, config.MODEL_PATH)
    joblib.dump(preprocessor, config.PREPROCESSING_PATH)

    dataset_summary = {
        'total_samples': int(len(df)),
        'train_samples': int(len(X_train)),
        'test_samples': int(len(X_test)),
        'positive_class_ratio': round(float(y.mean()), 4),
        'selected_model': best_model_name,
        'feature_names': feature_cols,
        'feature_importances': feature_imp_list,
        'model_comparison': metrics_summary
    }

    with open(config.METRICS_PATH, 'w') as f:
        json.dump(dataset_summary, f, indent=2)

    print("[SUCCESS] Best pipeline saved.")
    print("[SUCCESS] Metrics report saved.")
    return dataset_summary


if __name__ == '__main__':
    train_and_evaluate_models()
