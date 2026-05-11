import numpy as np
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from typing import Dict, Any, Tuple
import xgboost as xgb
import lightgbm as lgb
from sklearn.ensemble import RandomForestRegressor
import warnings

warnings.filterwarnings('ignore')


# Handle hyperparameter tuning for models
class ModelFineTuner:


    def __init__(self):
        self.best_params = {}


    # Fine-tune XGBoost hyperparameters"
    def tune_xgboost(self, X_train: np.ndarray, y_train: np.ndarray,
                     cv: int = 5, n_iter: int = 20) -> Dict:

        print("\nTuning XGBoost hyperparameters...")

        param_dist = {
            'n_estimators': [50, 100, 150, 200],
            'max_depth': [3, 5, 7, 9],
            'learning_rate': [0.01, 0.05, 0.1, 0.15],
            'subsample': [0.6, 0.8, 1.0],
            'colsample_bytree': [0.6, 0.8, 1.0],
            'min_child_weight': [1, 3, 5]
        }

        xgb_model = xgb.XGBRegressor(random_state=42, n_jobs=-1)

        random_search = RandomizedSearchCV(
            xgb_model, param_distributions=param_dist,
            n_iter=n_iter, cv=cv, scoring='neg_mean_squared_error',
            random_state=42, n_jobs=-1, verbose=0
        )

        random_search.fit(X_train, y_train)

        self.best_params['xgboost'] = random_search.best_params_
        print(f"Best XGBoost parameters: {random_search.best_params_}")
        print(f"Best score: {random_search.best_score_:.4f}")

        return random_search.best_params_

    # Fine-tune LightGBM hyperparameters
    def tune_lightgbm(self, X_train: np.ndarray, y_train: np.ndarray,
                      cv: int = 5, n_iter: int = 20) -> Dict:

        print("\nTuning LightGBM hyperparameters...")

        param_dist = {
            'n_estimators': [50, 100, 150, 200],
            'max_depth': [3, 5, 7, 9, -1],
            'learning_rate': [0.01, 0.05, 0.1, 0.15],
            'num_leaves': [31, 50, 100, 150],
            'subsample': [0.6, 0.8, 1.0],
            'colsample_bytree': [0.6, 0.8, 1.0],
            'reg_alpha': [0, 0.1, 1, 10],
            'reg_lambda': [0, 0.1, 1, 10]
        }

        lgb_model = lgb.LGBMRegressor(random_state=42, n_jobs=-1, verbose=-1)

        random_search = RandomizedSearchCV(
            lgb_model, param_distributions=param_dist,
            n_iter=n_iter, cv=cv, scoring='neg_mean_squared_error',
            random_state=42, n_jobs=-1, verbose=0
        )

        random_search.fit(X_train, y_train)

        self.best_params['lightgbm'] = random_search.best_params_
        print(f"Best LightGBM parameters: {random_search.best_params_}")
        print(f"Best score: {random_search.best_score_:.4f}")

        return random_search.best_params_

    # Fine-tune Random Forest hyperparameters
    def tune_random_forest(self, X_train: np.ndarray, y_train: np.ndarray,
                           cv: int = 5, n_iter: int = 15) -> Dict:

        print("\nTuning Random Forest hyperparameters...")

        param_dist = {
            'n_estimators': [50, 100, 200, 300],
            'max_depth': [5, 10, 15, 20, None],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4],
            'max_features': ['auto', 'sqrt', 'log2']
        }

        rf_model = RandomForestRegressor(random_state=42, n_jobs=-1)

        random_search = RandomizedSearchCV(
            rf_model, param_distributions=param_dist,
            n_iter=n_iter, cv=cv, scoring='neg_mean_squared_error',
            random_state=42, n_jobs=-1, verbose=0
        )

        random_search.fit(X_train, y_train)

        self.best_params['random_forest'] = random_search.best_params_
        print(f"Best Random Forest parameters: {random_search.best_params_}")
        print(f"Best score: {random_search.best_score_:.4f}")

        return random_search.best_params_

    # Get optimized model based on tuning results
    def get_optimized_model(self, model_type: str, X_train: np.ndarray,
                            y_train: np.ndarray) -> Any:

        if model_type == 'xgboost':
            params = self.tune_xgboost(X_train, y_train)
            return xgb.XGBRegressor(**params, random_state=42, n_jobs=-1)
        elif model_type == 'lightgbm':
            params = self.tune_lightgbm(X_train, y_train)
            return lgb.LGBMRegressor(**params, random_state=42, n_jobs=-1, verbose=-1)
        elif model_type == 'random_forest':
            params = self.tune_random_forest(X_train, y_train)
            return RandomForestRegressor(**params, random_state=42, n_jobs=-1)
        else:
            raise ValueError(f"Unknown model type: {model_type}")
