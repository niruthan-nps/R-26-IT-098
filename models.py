import numpy as np
from sklearn.ensemble import RandomForestClassifier, IsolationForest, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix
)
import pickle

import config

# Base class for fraud detection models
class FraudDetectionModel:


    def __init__(self, model_name='base_model'):
        self.model_name = model_name
        self.model = None
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.feature_names = None

    def fit(self, X, y):
        raise NotImplementedError("Subclasses must implement fit()")

    def predict(self, X):
        raise NotImplementedError("Subclasses must implement predict()")

    def predict_proba(self, X):
        raise NotImplementedError("Subclasses must implement predict_proba()")

    def evaluate(self, X, y):
        y_pred = self.predict(X)
        y_pred_proba = self.predict_proba(X)[:, 1] if hasattr(self, 'predict_proba') else None

        metrics = {
            'accuracy': accuracy_score(y, y_pred),
            'precision': precision_score(y, y_pred, zero_division=0),
            'recall': recall_score(y, y_pred, zero_division=0),
            'f1_score': f1_score(y, y_pred, zero_division=0),
            'confusion_matrix': confusion_matrix(y, y_pred).tolist()
        }

        if y_pred_proba is not None:
            metrics['roc_auc'] = roc_auc_score(y, y_pred_proba)

        return metrics

    def save_model(self, filepath):
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'model_name': self.model_name,
            'is_fitted': self.is_fitted,
            'feature_names': self.feature_names
        }

        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)

        print(f" Model saved to {filepath}")

    def load_model(self, filepath):
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)

        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.model_name = model_data['model_name']
        self.is_fitted = model_data['is_fitted']
        self.feature_names = model_data.get('feature_names')

        print(f"✓ Model loaded from {filepath}")

# Random Forest based fraud detection model
class RandomForestFraudDetector(FraudDetectionModel):


    def __init__(self):
        super().__init__(model_name='RandomForest')
        self.model = RandomForestClassifier(**config.RF_CONFIG)

    def fit(self, X, y):
        if hasattr(X, 'columns'):
            self.feature_names = list(X.columns)

        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        self.is_fitted = True

        return self

    def predict(self, X):
        if not self.is_fitted:
            raise ValueError("Model not fitted")

        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled)

    def predict_proba(self, X):
        if not self.is_fitted:
            raise ValueError("Model not fitted")

        X_scaled = self.scaler.transform(X)
        return self.model.predict_proba(X_scaled)

    def get_feature_importance(self):
        if not self.is_fitted:
            raise ValueError("Model not fitted")

        importance = self.model.feature_importances_

        if self.feature_names:
            feature_importance = dict(zip(self.feature_names, importance))
            feature_importance = dict(
                sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
            )
        else:
            feature_importance = {f'feature_{i}': imp for i, imp in enumerate(importance)}

        return feature_importance

# Factory function to get model by type
def get_model(model_type='random_forest'):

    models = {
        'random_forest': RandomForestFraudDetector,
    }

    if model_type not in models:
        raise ValueError(f"Unknown model type: {model_type}")

    return models[model_type]()