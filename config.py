import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
MODELS_DIR = os.path.join(BASE_DIR, 'models')
DATABASE_DIR = os.path.join(BASE_DIR, 'database')
DOCS_DIR = os.path.join(BASE_DIR, 'docs')

DATA_PATH = os.path.join(DATA_DIR, 'payments.csv')
MODEL_PATH = os.path.join(MODELS_DIR, 'model.pkl')
PREPROCESSING_PATH = os.path.join(MODELS_DIR, 'preprocessing.pkl')
METRICS_PATH = os.path.join(MODELS_DIR, 'metrics.json')
DB_PATH = os.path.join(DATABASE_DIR, 'payguard.db')

# Ensure required directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(DATABASE_DIR, exist_ok=True)
os.makedirs(DOCS_DIR, exist_ok=True)

# Data & Training Settings
SYNTHETIC_DATA_COUNT = 25000
RANDOM_SEED = 42

PORT = 5000
DEBUG = True
