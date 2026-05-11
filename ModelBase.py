
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.tree import DecisionTreeRegressor
from typing import Dict, Any, Optional
import warnings
warnings.filterwarnings('ignore')

from Utilities import ModelUtils

class BaseInventoryModel:

    # Base class for inventory prediction models
    def __init__(self, model_type: str = 'RandomForest', **kwargs):
        self.model_type = model_type
        self.model = None
        self.params = kwargs
        self.trained = False
        self.feature_importance_ = None

    # Build the ML model
    def build_model(self) -> None:

        raise NotImplementedError("Subclasses must implement build_model")


    #  Train the model
    def fit(self, X_train: pd.DataFrame, y_train: pd.Series) -> None:

        raise NotImplementedError("Subclasses must implement fit")

    # Make predictions
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if not self.trained:
            raise ValueError("Model not trained. Call fit() first.")
        
        return self.model.predict(X)

    # valuate model performance
    def evaluate(self, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, float]:

        if not self.trained:
            raise ValueError("Model not trained. Call fit() first.")
        
        y_pred = self.predict(X_test)
        metrics = ModelUtils.calculate_metrics(y_test.values, y_pred)
        
        return metrics

    # Get feature importance
    def get_feature_importance(self, feature_names: list) -> pd.DataFrame:
        if not hasattr(self.model, 'feature_importances_'):
            return None
        
        importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return importance_df


# Random Forest model for inventory prediction
class RandomForestModel(BaseInventoryModel):

    def __init__(self, 
                 n_estimators: int = 100,
                 max_depth: int = 15,
                 min_samples_split: int = 5,
                 random_state: int = 42,
                 **kwargs):

        super().__init__(model_type='RandomForest')
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        self.build_model()


    # Build Random Forest model
    def build_model(self) -> None:

        self.model = RandomForestRegressor(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            min_samples_split=self.min_samples_split,
            random_state=self.random_state,
            n_jobs=-1,
            verbose=0
        )
        print(f" Random Forest model created")
        print(f"  Parameters: n_estimators={self.n_estimators}, "
              f"max_depth={self.max_depth}, min_samples_split={self.min_samples_split}")

    # Train Random Forest model
    def fit(self, X_train: pd.DataFrame, y_train: pd.Series) -> None:

        print(f"\nTraining Random Forest model...")
        print(f"  Training samples: {len(X_train)}")
        print(f"  Features: {X_train.shape[1]}")
        
        self.model.fit(X_train, y_train)
        self.trained = True
        
        # Calculate training score
        train_pred = self.model.predict(X_train)
        train_metrics = ModelUtils.calculate_metrics(y_train.values, train_pred)
        
        print(f"  Training R²: {train_metrics['R2']:.4f}")
        print(f"  Training RMSE: {train_metrics['RMSE']:.2f}")
        print(f"✓ Model training complete")


# Gradient Boosting model for inventory prediction
class GradientBoostingModel(BaseInventoryModel):
    
    def __init__(self,
                 n_estimators: int = 100,
                 max_depth: int = 5,
                 learning_rate: float = 0.1,
                 random_state: int = 42,
                 **kwargs):

        super().__init__(model_type='GradientBoosting')
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.learning_rate = learning_rate
        self.random_state = random_state
        self.build_model()

    # Build Gradient Boosting model"
    def build_model(self) -> None:

        self.model = GradientBoostingRegressor(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            learning_rate=self.learning_rate,
            random_state=self.random_state,
            verbose=0
        )
        print(f" Gradient Boosting model created")
        print(f"  Parameters: n_estimators={self.n_estimators}, "
              f"max_depth={self.max_depth}, learning_rate={self.learning_rate}")

    #         Train Gradient Boosting model
    def fit(self, X_train: pd.DataFrame, y_train: pd.Series) -> None:

        print(f"\nTraining Gradient Boosting model...")
        print(f"  Training samples: {len(X_train)}")
        print(f"  Features: {X_train.shape[1]}")
        
        self.model.fit(X_train, y_train)
        self.trained = True
        
        # Calculate training score
        train_pred = self.model.predict(X_train)
        train_metrics = ModelUtils.calculate_metrics(y_train.values, train_pred)
        
        print(f"  Training R²: {train_metrics['R2']:.4f}")
        print(f"  Training RMSE: {train_metrics['RMSE']:.2f}")
        print(f"✓ Model training complete")


# Linear Regression model for inventory prediction
class LinearModel(BaseInventoryModel):
    
    def __init__(self, alpha: float = 1.0, **kwargs):
        super().__init__(model_type='Linear')
        self.alpha = alpha
        self.build_model()

    # Build Linear model
    def build_model(self) -> None:
        if self.alpha > 0:
            self.model = Ridge(alpha=self.alpha)
            print(f"✓ Ridge Regression model created (alpha={self.alpha})")
        else:
            self.model = LinearRegression()
            print(f"✓ Linear Regression model created")

    # Train Linear model
    def fit(self, X_train: pd.DataFrame, y_train: pd.Series) -> None:

        print(f"\nTraining Linear model...")
        print(f"  Training samples: {len(X_train)}")
        print(f"  Features: {X_train.shape[1]}")
        
        self.model.fit(X_train, y_train)
        self.trained = True
        
        # Calculate training score
        train_pred = self.model.predict(X_train)
        train_metrics = ModelUtils.calculate_metrics(y_train.values, train_pred)
        
        print(f"  Training R²: {train_metrics['R2']:.4f}")
        print(f"  Training RMSE: {train_metrics['RMSE']:.2f}")
        print(f" Model training complete")


# Factory class to create models
class ModelFactory:

    
    @staticmethod
    def create_model(model_type: str, **kwargs) -> BaseInventoryModel:
        model_type = model_type.lower()
        
        if model_type == 'randomforest' or model_type == 'rf':
            return RandomForestModel(**kwargs)
        elif model_type == 'gradientboosting' or model_type == 'gb':
            return GradientBoostingModel(**kwargs)
        elif model_type == 'linear':
            return LinearModel(**kwargs)
        else:
            raise ValueError(f"Unknown model type: {model_type}. "
                           f"Choose from: RandomForest, GradientBoosting, Linear")

    # Get list of available model types
    @staticmethod
    def get_available_models() -> list:

        return ['RandomForest', 'GradientBoosting', 'Linear']

