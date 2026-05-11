import os
from pathlib import Path

# PROJECT PATHS
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
MODELS_DIR = BASE_DIR / 'models'
LOGS_DIR = BASE_DIR / 'logs'
OUTPUTS_DIR = BASE_DIR / 'outputs'

# Create directories if they don't exist
for directory in [DATA_DIR, MODELS_DIR, LOGS_DIR, OUTPUTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Data paths
DATASET_PATH = BASE_DIR / 'dataset.csv'
PROCESSED_DATA_PATH = DATA_DIR / 'processed_data.pkl'
TRAIN_DATA_PATH = DATA_DIR / 'train_data.pkl'
TEST_DATA_PATH = DATA_DIR / 'test_data.pkl'

# Model paths
RF_MODEL_PATH = MODELS_DIR / 'random_forest_model.pkl'
ISO_FOREST_MODEL_PATH = MODELS_DIR / 'isolation_forest_model.pkl'
SCALER_PATH = MODELS_DIR / 'scaler.pkl'
BEST_MODEL_PATH = MODELS_DIR / 'best_model.pkl'

# Output paths
PREDICTIONS_PATH = OUTPUTS_DIR / 'predictions.csv'
METRICS_PATH = OUTPUTS_DIR / 'metrics.json'
FEATURE_IMPORTANCE_PATH = OUTPUTS_DIR / 'feature_importance.csv'


# DATA PROCESSING CONFIGURATION
QUALITY_THRESHOLD = 70
DELAY_THRESHOLD = 5
QUANTITY_DISCREPANCY_THRESHOLD = 0.1

AGGREGATION_CONFIG = {
    'quality_score': ['mean', 'std', 'min', 'max'],
    'delivery_delay_days': ['mean', 'max', 'std', 'median'],
    'ordered_quantity': ['sum', 'mean'],
    'delivered_quantity': ['sum', 'mean'],
    'unit_price': ['mean', 'std', 'min', 'max'],
    'products_offered': ['max', 'mean'],
    'has_quality_issue': ['sum', 'mean'],
    'has_delay_issue': ['sum', 'mean'],
    'has_quantity_issue': ['sum', 'mean'],
    'is_fraudulent': ['max', 'mean']
}

TEST_SIZE = 0.3
RANDOM_STATE = 42
STRATIFY = True


# MODEL CONFIGURATION
RF_CONFIG = {
    'n_estimators': 100,
    'max_depth': 10,
    'min_samples_split': 5,
    'min_samples_leaf': 2,
    'max_features': 'sqrt',
    'random_state': RANDOM_STATE,
    'n_jobs': -1,
    'class_weight': 'balanced'
}

ISO_FOREST_CONFIG = {
    'n_estimators': 100,
    'contamination': 0.1,
    'max_samples': 256,
    'random_state': RANDOM_STATE,
    'n_jobs': -1
}

GB_CONFIG = {
    'n_estimators': 100,
    'learning_rate': 0.1,
    'max_depth': 5,
    'min_samples_split': 5,
    'min_samples_leaf': 2,
    'subsample': 0.8,
    'random_state': RANDOM_STATE
}

LR_CONFIG = {
    'C': 1.0,
    'penalty': 'l2',
    'solver': 'lbfgs',
    'max_iter': 1000,
    'random_state': RANDOM_STATE,
    'class_weight': 'balanced'
}


# FEATURE SELECTION
FEATURE_COLUMNS = [
    'quality_score_mean',
    'quality_score_std',
    'quality_score_min',
    'quality_score_max',
    'delivery_delay_days_mean',
    'delivery_delay_days_max',
    'delivery_delay_days_std',
    'delivery_delay_days_median',
    'unit_price_mean',
    'unit_price_std',
    'unit_price_min',
    'unit_price_max',
    'products_offered_max',
    'products_offered_mean',
    'has_quality_issue_sum',
    'has_quality_issue_mean',
    'has_delay_issue_sum',
    'has_delay_issue_mean',
    'has_quantity_issue_sum',
    'has_quantity_issue_mean',
    'quantity_accuracy',
    'total_issues',
    'issue_rate',
    'risk_score'
]

TARGET_COLUMN = 'is_fraudulent_max'


# TRAINING CONFIGURATION
CV_FOLDS = 5
CV_SCORING = 'roc_auc'
MODEL_SELECTION_METRIC = 'roc_auc'


# PREDICTION CONFIGURATION

FRAUD_PROBABILITY_THRESHOLDS = {
    'low_risk': 0.3,
    'medium_risk': 0.6,
    'high_risk': 1.0
}

RISK_SCORE_WEIGHTS = {
    'quality_weight': 0.3,
    'delay_weight': 2.0,
    'quantity_weight': 0.5,
    'issue_rate_weight': 30.0
}

PREDICTION_COLUMNS = [
    'supplier_id',
    'fraud_probability',
    'risk_level',
    'risk_score',
    'quality_score_mean',
    'delivery_delay_days_mean',
    'quantity_accuracy',
    'total_issues',
    'issue_rate',
    'recommendation'
]

CLASSIFICATION_THRESHOLD = 0.5


# SYSTEM SETTINGS
NUMPY_SEED = 42
SKLEARN_SEED = 42
N_JOBS = -1
VERBOSE = 1


 # Convert fraud probability to risk level
def get_risk_level(fraud_probability):

    if fraud_probability < FRAUD_PROBABILITY_THRESHOLDS['low_risk']:
        return 'Low Risk'
    elif fraud_probability < FRAUD_PROBABILITY_THRESHOLDS['medium_risk']:
        return 'Medium Risk'
    else:
        return 'High Risk'

# Calculate composite risk score
def calculate_risk_score(quality_mean, delay_mean, quantity_accuracy, issue_rate):

    weights = RISK_SCORE_WEIGHTS
    score = (
        (100 - quality_mean) * weights['quality_weight'] +
        delay_mean * weights['delay_weight'] +
        (100 - quantity_accuracy) * weights['quantity_weight'] +
        issue_rate * weights['issue_rate_weight']
    )
    return score

# Get action recommendation based on risk assessment
def get_recommendation(risk_level, fraud_probability):

    if risk_level == 'Low Risk':
        return 'Continue relationship - Monitor quarterly'
    elif risk_level == 'Medium Risk':
        return 'Caution required - Monthly review recommended'
    else:
        if fraud_probability > 0.8:
            return 'Critical risk - Immediate action required'
        else:
            return 'High risk - Weekly monitoring required'