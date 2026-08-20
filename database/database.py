import sqlite3
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


def get_db_connection():
    os.makedirs(os.path.dirname(config.DB_PATH), exist_ok=True)
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS investigations (
            investigation_id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            amount REAL NOT NULL,
            currency TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            failure_reason TEXT NOT NULL,
            failure_category TEXT NOT NULL,
            retry_probability REAL NOT NULL,
            confidence_level TEXT NOT NULL,
            recommendation_code TEXT NOT NULL,
            recommendation_title TEXT NOT NULL,
            result_json TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()
    print("[SUCCESS] SQLite Database initialized successfully.")


if __name__ == '__main__':
    init_db()
