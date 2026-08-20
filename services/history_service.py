import json
import sqlite3
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.database import get_db_connection, init_db


class HistoryService:
    """
    Manages persistence and lookup of synthetic payment investigation records.
    Never stores sensitive credit card or personal credentials.
    """

    def __init__(self):
        init_db()

    def save_investigation(self, result: dict):
        if not isinstance(result, dict) or result.get('status') != 'SUCCESS':
            return

        tx = result.get('transaction', {})
        rec = result.get('recommendation', {})

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT OR REPLACE INTO investigations (
                investigation_id, timestamp, amount, currency, payment_method,
                failure_reason, failure_category, retry_probability, confidence_level,
                recommendation_code, recommendation_title, result_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            result.get('investigation_id'),
            result.get('timestamp'),
            float(tx.get('amount', 0.0)),
            str(tx.get('currency', 'INR')),
            str(tx.get('payment_method', 'UPI')),
            str(result.get('root_cause', 'UNKNOWN')),
            str(result.get('failure_category', 'UNKNOWN')),
            float(result.get('retry_probability', 0.0)),
            str(result.get('confidence_level', 'Low')),
            str(rec.get('recommendation_code', 'INSUFFICIENT_INFORMATION')),
            str(rec.get('recommendation_title', 'Unknown')),
            json.dumps(result)
        ))

        conn.commit()
        conn.close()

    def get_recent_investigations(self, limit: int = 50) -> list[dict]:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT investigation_id, timestamp, amount, currency, payment_method,
                   failure_reason, failure_category, retry_probability, confidence_level,
                   recommendation_code, recommendation_title
            FROM investigations
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))

        rows = cursor.fetchall()
        conn.close()

        items = []
        for r in rows:
            items.append({
                'investigation_id': r['investigation_id'],
                'timestamp': r['timestamp'],
                'amount': r['amount'],
                'currency': r['currency'],
                'payment_method': r['payment_method'],
                'failure_reason': r['failure_reason'],
                'failure_category': r['failure_category'],
                'retry_probability': r['retry_probability'],
                'retry_probability_percentage': round(r['retry_probability'] * 100, 1),
                'confidence_level': r['confidence_level'],
                'recommendation_code': r['recommendation_code'],
                'recommendation_title': r['recommendation_title']
            })
        return items

    def get_investigation_by_id(self, inv_id: str) -> dict:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT result_json FROM investigations WHERE investigation_id = ?
        ''', (inv_id,))

        row = cursor.fetchone()
        conn.close()

        if row:
            return json.loads(row['result_json'])
        return None

    def get_dashboard_summary(self) -> dict:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT COUNT(*) as total FROM investigations')
        total = cursor.fetchone()['total']

        if total == 0:
            conn.close()
            return {
                'total_investigations': 0,
                'avg_retry_probability': 68.4,
                'temporary_failures': 0,
                'persistent_failures': 0,
                'user_action_failures': 0,
                'retry_success_rate': 74.2
            }

        cursor.execute('SELECT AVG(retry_probability) as avg_prob FROM investigations')
        avg_prob = cursor.fetchone()['avg_prob'] or 0.0

        cursor.execute("SELECT COUNT(*) as cnt FROM investigations WHERE failure_category = 'TEMPORARY'")
        temp_cnt = cursor.fetchone()['cnt']

        cursor.execute("SELECT COUNT(*) as cnt FROM investigations WHERE failure_category = 'PERSISTENT'")
        pers_cnt = cursor.fetchone()['cnt']

        cursor.execute("SELECT COUNT(*) as cnt FROM investigations WHERE failure_category = 'USER_ACTION_REQUIRED'")
        user_cnt = cursor.fetchone()['cnt']

        conn.close()

        return {
            'total_investigations': total,
            'avg_retry_probability': round(float(avg_prob) * 100, 1),
            'temporary_failures': temp_cnt,
            'persistent_failures': pers_cnt,
            'user_action_failures': user_cnt,
            'retry_success_rate': round(float(avg_prob) * 100, 1)
        }
