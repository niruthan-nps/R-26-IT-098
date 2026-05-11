import numpy as np
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, classification_report, roc_auc_score
import xgboost as xgb
import lightgbm as lgb
from typing import Dict, Any, Tuple, Optional
import warnings

warnings.filterwarnings('ignore')

# Define and manage all models for route optimization
class RouteModels:


    def __init__(self):
        self.models = {}
        self.metrics = {}
        self.feature_importance = {}


 # Return models for cost prediction"
    def get_cost_models(self) -> Dict[str, Any]:

        return {
            'xgboost': xgb.XGBRegressor(
                n_estimators=100, max_depth=6, learning_rate=0.1,
                random_state=42, n_jobs=-1
            ),
            'lightgbm': lgb.LGBMRegressor(
                n_estimators=100, max_depth=6, learning_rate=0.1,
                random_state=42, n_jobs=-1
            ),
            'random_forest': RandomForestRegressor(
                n_estimators=100, max_depth=10, random_state=42, n_jobs=-1
            ),
            'gradient_boosting': GradientBoostingRegressor(
                n_estimators=100, learning_rate=0.1, random_state=42
            )
        }


# Return model for duration prediction
    def get_duration_model(self) -> Any:

        return xgb.XGBRegressor(
            n_estimators=150,
            max_depth=7,
            learning_rate=0.08,
            random_state=42,
            n_jobs=-1
        )


# Return model for reliability prediction
    def get_reliability_model(self) -> Any:

        return RandomForestRegressor(
            n_estimators=200,
            max_depth=12,
            min_samples_split=5,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1
        )


# Return model for carbon emission prediction
    def get_carbon_model(self) -> Any:

        return lgb.LGBMRegressor(
            n_estimators=150,
            max_depth=8,
            learning_rate=0.1,
            random_state=42,
            n_jobs=-1
        )

# Return model for route type classification
    def get_route_classifier(self) -> Any:

        return RandomForestClassifier(
            n_estimators=100,
            max_depth=8,
            random_state=42,
            n_jobs=-1
        )

    def evaluate_regression_model(self, model: Any, X_test: np.ndarray,
                                  y_test: np.ndarray, model_name: str) -> Dict:

        y_pred = model.predict(X_test)

        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)

        metrics = {'rmse': rmse, 'mae': mae, 'r2': r2}

        print(f"{model_name:15} | RMSE: {rmse:,.2f} | MAE: {mae:,.2f} | R²: {r2:.4f}")

        return metrics

    def evaluate_classifier(self, model: Any, X_test: np.ndarray,
                            y_test: np.ndarray, target_names: list = ['SHIP', 'AIR']) -> Dict:

        y_pred = model.predict(X_test)

        print(f"\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=target_names))

        auc_score = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
        print(f"AUC-ROC Score: {auc_score:.3f}")

        return {'auc': auc_score}