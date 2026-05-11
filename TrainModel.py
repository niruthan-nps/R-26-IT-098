import pandas as pd
import numpy as np
import joblib
import json
import os
from datetime import datetime
from sklearn.model_selection import train_test_split
from typing import Dict, Optional
import warnings

from load import DataLoader
from featureEng import FeatureEngineer
from Model import RouteModels
from Finetune import ModelFineTuner

warnings.filterwarnings('ignore')

# Main trainer for all route optimization models
class ModelTrainer:

    def __init__(self, data_path: str = 'enhanced_route_dataset.csv'):
        self.data_path = data_path
        self.df = None
        self.feature_engineer = FeatureEngineer()
        self.models = RouteModels()
        self.fine_tuner = ModelFineTuner()
        self.trained_models = {}
        self.metrics = {}


# Load dataset and prepare for training
    def load_and_preprocess_data(self):

        print("\n" + "=" * 60)
        print("LOADING AND PREPROCESSING DATA")
        print("=" * 60)

        # Load data
        loader = DataLoader(self.data_path)
        self.df = loader.load_data()

        # Validate data
        is_valid, issues = loader.validate_data()
        if not is_valid:
            print(f"⚠ Data validation issues: {issues}")

        # Add temporal features
        self.df = self.feature_engineer.add_temporal_features(self.df)

        # Encode categorical features
        self.df = self.feature_engineer.encode_categorical_features(self.df, fit=True)

        # Prepare feature matrix
        X = self.feature_engineer.prepare_features(self.df, fit_scaler=True)

        print(f"\n✓ Preprocessed {len(self.df)} samples with {len(self.feature_engineer.feature_cols)} features")

        return X


# Train model for predicting total cost
    def train_cost_prediction_model(self, X: np.ndarray, fine_tune: bool = False):


        print("Training Cost Prediction Model")


        y = self.df['total_cost_usd'].values

        # Remove NaN values
        mask = ~np.isnan(y)
        X_clean = X[mask]
        y_clean = y[mask]

        X_train, X_test, y_train, y_test = train_test_split(
            X_clean, y_clean, test_size=0.2, random_state=42
        )

        best_model = None
        best_rmse = float('inf')
        best_mae = float('inf')

        # Get candidate models
        candidate_models = self.models.get_cost_models()

        for name, model in candidate_models.items():
            print(f"\nTraining {name}...")

            # Optionally fine-tune
            if fine_tune and name in ['xgboost', 'lightgbm', 'random_forest']:
                model = self.fine_tuner.get_optimized_model(name, X_train, y_train)
            else:
                model.fit(X_train, y_train)

            # Evaluate
            metrics = self.models.evaluate_regression_model(model, X_test, y_test, name)

            if metrics['rmse'] < best_rmse:
                best_rmse = metrics['rmse']
                best_mae = metrics['mae']
                best_model = model
                self.trained_models['cost_model'] = model
                self.metrics['cost_model'] = metrics

        print(f"\n✓ Best Cost Model: {best_model.__class__.__name__}")
        print(f"  RMSE: ${best_rmse:,.2f}, MAE: ${best_mae:,.2f}")

        return best_model


# Train model for predicting duration
    def train_duration_prediction_model(self, X: np.ndarray):

        print("\n" + "=" * 60)
        print("Training Duration Prediction Model")
        print("=" * 60)

        y = self.df['duration_hours'].values

        # Remove NaN values
        mask = ~np.isnan(y)
        X_clean = X[mask]
        y_clean = y[mask]

        X_train, X_test, y_train, y_test = train_test_split(
            X_clean, y_clean, test_size=0.2, random_state=42
        )

        model = self.models.get_duration_model()
        model.fit(X_train, y_train)

        metrics = self.models.evaluate_regression_model(model, X_test, y_test, "XGBoost")

        self.trained_models['duration_model'] = model
        self.metrics['duration_model'] = metrics

        return model
    # Train model for predicting reliability score
    def train_reliability_prediction_model(self, X: np.ndarray):

        print("\n" + "=" * 60)
        print("Training Reliability Prediction Model")
        print("=" * 60)

        y = self.df['reliability_score'].values

        # Remove NaN values
        mask = ~np.isnan(y)
        X_clean = X[mask]
        y_clean = y[mask]

        X_train, X_test, y_train, y_test = train_test_split(
            X_clean, y_clean, test_size=0.2, random_state=42
        )

        model = self.models.get_reliability_model()
        model.fit(X_train, y_train)

        metrics = self.models.evaluate_regression_model(model, X_test, y_test, "Random Forest")

        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': self.feature_engineer.feature_cols,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)

        print("\nTop 10 Most Important Features for Reliability:")
        print(feature_importance.head(10))

        self.trained_models['reliability_model'] = model
        self.metrics['reliability_model'] = metrics

        return model

    # Train model for predicting carbon emissions
    def train_carbon_emission_model(self, X: np.ndarray):

        print("\n" + "=" * 60)
        print("Training Carbon Emission Prediction Model")
        print("=" * 60)

        y = self.df['carbon_emissions_tons'].values

        # Remove NaN values
        mask = ~np.isnan(y)
        X_clean = X[mask]
        y_clean = y[mask]

        X_train, X_test, y_train, y_test = train_test_split(
            X_clean, y_clean, test_size=0.2, random_state=42
        )

        model = self.models.get_carbon_model()
        model.fit(X_train, y_train)

        metrics = self.models.evaluate_regression_model(model, X_test, y_test, "LightGBM")

        self.trained_models['carbon_model'] = model
        self.metrics['carbon_model'] = metrics

        return model


     # Train classifier for route type (SHIP vs AIR)"
    def train_route_classifier(self, X: np.ndarray):

        print("\n" + "=" * 60)
        print("Training Route Type Classifier")
        print("=" * 60)

        if 'transport_mode_encoded' in self.df.columns:
            y = self.df['transport_mode_encoded'].values
        else:
            y = self.df['transport_mode'].map({'SHIP': 0, 'AIR': 1}).values

        # Remove NaN values
        mask = ~np.isnan(y)
        X_clean = X[mask]
        y_clean = y[mask]

        X_train, X_test, y_train, y_test = train_test_split(
            X_clean, y_clean, test_size=0.2, random_state=42
        )

        model = self.models.get_route_classifier()
        model.fit(X_train, y_train)

        metrics = self.models.evaluate_classifier(model, X_test, y_test)

        self.trained_models['route_classifier'] = model
        self.metrics['route_classifier'] = metrics

        return model

    # Save all trained models and preprocessors"
    def save_models(self, save_dir: str = 'models'):

        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        # Save models
        for model_name, model in self.trained_models.items():
            joblib.dump(model, f'{save_dir}/{model_name}.pkl')
            print(f"✓ Saved {model_name} to {save_dir}/{model_name}.pkl")

        # Save preprocessors
        if self.feature_engineer.scaler:
            joblib.dump(self.feature_engineer.scaler, f'{save_dir}/scaler.pkl')
            print(f" Saved scaler to {save_dir}/scaler.pkl")

        if self.feature_engineer.encoders:
            joblib.dump(self.feature_engineer.encoders, f'{save_dir}/encoders.pkl')
            print(f" Saved encoders to {save_dir}/encoders.pkl")

        joblib.dump(self.feature_engineer.feature_cols, f'{save_dir}/feature_cols.pkl')
        print(f"✓ Saved feature columns to {save_dir}/feature_cols.pkl")

        # Save model metadata
        metadata = {
            'training_date': datetime.now().isoformat(),
            'num_samples': len(self.df),
            'num_features': len(self.feature_engineer.feature_cols),
            'feature_names': self.feature_engineer.feature_cols,
            'models_trained': list(self.trained_models.keys()),
            'performance_metrics': {
                k: {str(k2): float(v2) if isinstance(v2, (np.floating, float)) else v2
                    for k2, v2 in v.items()}
                for k, v in self.metrics.items()
            }
        }

        with open(f'{save_dir}/model_metadata.json', 'w') as f:
            json.dump(metadata, f, indent=2)

        print(f"\n✓ All artifacts saved to '{save_dir}/'")

    def train_all_models(self, fine_tune: bool = False):

        print("INTELLIGENT ROUTE OPTIMIZATION SYSTEM - TRAINING")


        # Load and preprocess data
        X = self.load_and_preprocess_data()

        # Train all prediction models
        self.train_cost_prediction_model(X, fine_tune=fine_tune)
        self.train_duration_prediction_model(X)
        self.train_reliability_prediction_model(X)
        self.train_carbon_emission_model(X)
        self.train_route_classifier(X)

        # Save all models
        self.save_models()

        # Print summary
        print("\n" + "=" * 60)
        print("TRAINING SUMMARY")
        print("=" * 60)
        for model_name, metrics in self.metrics.items():
            print(f"\n{model_name}:")
            for metric_name, value in metrics.items():
                if isinstance(value, float):
                    print(f"  {metric_name}: {value:.4f}")
                else:
                    print(f"  {metric_name}: {value}")


        print(" TRAINING COMPLETED SUCCESSFULLY!")


        return self.trained_models


if __name__ == "__main__":
    trainer = ModelTrainer('enhanced_route_dataset.csv')
    trainer.train_all_models(fine_tune=False)