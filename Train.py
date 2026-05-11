
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, classification_report, roc_auc_score
import xgboost as xgb
import lightgbm as lgb
import joblib
import warnings
import json
from datetime import datetime
import os

warnings.filterwarnings('ignore')



# Initialize trainer with enhanced dataset
class RouteOptimizationTrainer:
    def __init__(self, data_path: str = 'enhanced_route_dataset.csv'):

        self.data_path = data_path
        self.df = None
        self.models = {}
        self.scaler = None
        self.encoders = {}
        self.feature_importance = {}
        self.metrics = {}


    # Load dataset and prepare features for training
    def load_and_preprocess_data(self):

        print("Loading enhanced dataset...")
        self.df = pd.read_csv(self.data_path)

        print(f"Dataset shape: {self.df.shape}")
        print(f"Columns: {list(self.df.columns)}")

        # Convert timestamp to datetime
        if 'timestamp' in self.df.columns:
            self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
            self.df['hour'] = self.df['timestamp'].dt.hour
            self.df['day_of_week'] = self.df['timestamp'].dt.dayofweek
            self.df['month'] = self.df['timestamp'].dt.month
        else:
            # Add synthetic temporal features
            self.df['hour'] = np.random.randint(0, 24, len(self.df))
            self.df['day_of_week'] = np.random.randint(0, 7, len(self.df))
            self.df['month'] = np.random.randint(1, 13, len(self.df))

        # Encode categorical variables
        categorical_cols = ['transport_mode', 'origin', 'destination', 'vessel_type',
                            'aircraft_type', 'season', 'climate_risk_level']

        for col in categorical_cols:
            if col in self.df.columns:
                self.encoders[col] = LabelEncoder()
                # Handle NaN values
                self.df[col] = self.df[col].fillna('UNKNOWN')
                self.df[f'{col}_encoded'] = self.encoders[col].fit_transform(self.df[col].astype(str))

        # Define feature columns for different prediction tasks
        self.base_features = [
            'distance_km', 'distance_nm', 'speed_knots',
            'climate_wave_height_m', 'climate_wind_speed_knots',
            'climate_ice_risk_percent', 'climate_hurricane_risk_percent',
            'climate_fog_risk_percent', 'climate_visibility_km',
            'climate_turbulence_index', 'climate_thunderstorm_risk_percent',
            'climate_icing_risk_percent', 'climate_jet_stream_strength_knots',
            'congestion_index_origin', 'congestion_index_dest',
            'traffic_index_origin', 'traffic_index_dest',
            'hour', 'day_of_week', 'month'
        ]

        # Add encoded categorical features
        encoded_cols = [f'{col}_encoded' for col in categorical_cols if f'{col}_encoded' in self.df.columns]
        self.feature_cols = [col for col in self.base_features + encoded_cols if col in self.df.columns]

        # Remove columns with all NaN values
        self.feature_cols = [col for col in self.feature_cols if self.df[col].notna().any()]

        print(f"\nPreprocessed {len(self.df)} samples with {len(self.feature_cols)} features")
        print(f"Features: {self.feature_cols[:10]}...")


 # Prepare feature matrix
    def prepare_features(self, df=None):

        if df is None:
            df = self.df

        X = df[self.feature_cols].copy()

        # Handle missing values
        X = X.fillna(X.median() if len(X) > 0 else 0)

        # Scale features
        if self.scaler is None:
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = self.scaler.transform(X)

        return X_scaled


# Train model for predicting total cost"
    def train_cost_prediction_model(self):


        print("Training Cost Prediction Model")


        X = self.prepare_features()
        y = self.df['total_cost_usd'].values

        # Remove any NaN values
        mask = ~np.isnan(y)
        X = X[mask]
        y = y[mask]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # Try multiple models
        models = {
            'xgboost': xgb.XGBRegressor(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42, n_jobs=-1),
            'lightgbm': lgb.LGBMRegressor(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42, n_jobs=-1),
            'random_forest': RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1),
            'gradient_boosting': GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
        }

        best_model = None
        best_rmse = float('inf')
        best_mae = float('inf')

        for name, model in models.items():
            print(f"\nTraining {name}...")
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)

            rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)

            print(f"{name:15} | RMSE: ${rmse:,.2f} | MAE: ${mae:,.2f} | R²: {r2:.4f}")

            if rmse < best_rmse:
                best_rmse = rmse
                best_mae = mae
                best_model = model
                self.models['cost_model'] = model
                self.metrics['cost_model'] = {'rmse': rmse, 'mae': mae, 'r2': r2}

        print(f"\n Best Cost Model: {best_model.__class__.__name__}")
        print(f"  RMSE: ${best_rmse:,.2f}, MAE: ${best_mae:,.2f}")

        return best_model
# Train model for predicting duration
    def train_duration_prediction_model(self):


        print("Training Duration Prediction Model")


        X = self.prepare_features()
        y = self.df['duration_hours'].values

        # Remove any NaN values
        mask = ~np.isnan(y)
        X = X[mask]
        y = y[mask]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # Use XGBoost for duration prediction
        model = xgb.XGBRegressor(
            n_estimators=150,
            max_depth=7,
            learning_rate=0.08,
            random_state=42,
            n_jobs=-1
        )

        print("Training XGBoost model...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)

        print(f"\nDuration Model Performance:")
        print(f"  RMSE: {rmse:.2f} hours")
        print(f"  MAE: {mae:.2f} hours")
        print(f"  R²: {r2:.4f}")

        self.models['duration_model'] = model
        self.metrics['duration_model'] = {'rmse': rmse, 'mae': mae, 'r2': r2}
        return model

    def train_reliability_prediction_model(self):
        """"""
        print("\n" + "=" * 60)
        print("Training Reliability Prediction Model")
        print("=" * 60)

        X = self.prepare_features()
        y = self.df['reliability_score'].values

        # Remove any NaN values
        mask = ~np.isnan(y)
        X = X[mask]
        y = y[mask]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        model = RandomForestRegressor(
            n_estimators=200,
            max_depth=12,
            min_samples_split=5,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1
        )

        print("Training Random Forest model...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)

        print(f"\nReliability Model Performance:")
        print(f"  RMSE: {rmse:.3f}")
        print(f"  MAE: {mae:.3f}")
        print(f"  R²: {r2:.4f}")

        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': self.feature_cols,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)

        print("\nTop 10 Most Important Features for Reliability:")
        print(feature_importance.head(10))

        self.feature_importance['reliability'] = feature_importance
        self.models['reliability_model'] = model
        self.metrics['reliability_model'] = {'rmse': rmse, 'mae': mae, 'r2': r2}
        return model

    def train_carbon_emission_model(self):
        """Train model for predicting carbon emissions"""
        print("\n" + "=" * 60)
        print("Training Carbon Emission Prediction Model")
        print("=" * 60)

        X = self.prepare_features()
        y = self.df['carbon_emissions_tons'].values

        # Remove any NaN values
        mask = ~np.isnan(y)
        X = X[mask]
        y = y[mask]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        model = lgb.LGBMRegressor(
            n_estimators=150,
            max_depth=8,
            learning_rate=0.1,
            random_state=42,
            n_jobs=-1
        )

        print("Training LightGBM model...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)

        print(f"\nCarbon Emission Model Performance:")
        print(f"  RMSE: {rmse:.2f} tons")
        print(f"  MAE: {mae:.2f} tons")
        print(f"  R²: {r2:.4f}")

        self.models['carbon_model'] = model
        self.metrics['carbon_model'] = {'rmse': rmse, 'mae': mae, 'r2': r2}
        return model

    def train_route_classifier(self):
        """Train classifier for route type (SHIP vs AIR)"""
        print("\n" + "=" * 60)
        print("Training Route Type Classifier")
        print("=" * 60)

        X = self.prepare_features()
        y = (self.df['transport_mode_encoded'].values if 'transport_mode_encoded' in self.df.columns
             else self.df['transport_mode'].map({'SHIP': 0, 'AIR': 1}).values)

        # Remove any NaN values
        mask = ~np.isnan(y)
        X = X[mask]
        y = y[mask]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=8,
            random_state=42,
            n_jobs=-1
        )

        print("Training Random Forest Classifier...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        print(f"\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=['SHIP', 'AIR']))

        auc_score = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
        print(f"AUC-ROC Score: {auc_score:.3f}")

        self.models['route_classifier'] = model
        self.metrics['route_classifier'] = {'auc': auc_score}
        return model

    def save_models(self, save_dir: str = 'models'):
        """Save all trained models and preprocessors"""
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        # Save models
        for model_name, model in self.models.items():
            joblib.dump(model, f'{save_dir}/{model_name}.pkl')
            print(f"✓ Saved {model_name} to {save_dir}/{model_name}.pkl")

        # Save preprocessors
        if self.scaler:
            joblib.dump(self.scaler, f'{save_dir}/scaler.pkl')
            print(f"✓ Saved scaler to {save_dir}/scaler.pkl")

        if self.encoders:
            joblib.dump(self.encoders, f'{save_dir}/encoders.pkl')
            print(f"✓ Saved encoders to {save_dir}/encoders.pkl")

        joblib.dump(self.feature_cols, f'{save_dir}/feature_cols.pkl')
        print(f"✓ Saved feature columns to {save_dir}/feature_cols.pkl")

        # Save model metadata
        metadata = {
            'training_date': datetime.now().isoformat(),
            'num_samples': len(self.df),
            'num_features': len(self.feature_cols),
            'feature_names': self.feature_cols,
            'models_trained': list(self.models.keys()),
            'performance_metrics': {k: {str(k2): float(v2) if isinstance(v2, (np.floating, float)) else v2
                                        for k2, v2 in v.items()}
                                    for k, v in self.metrics.items()}
        }

        with open(f'{save_dir}/model_metadata.json', 'w') as f:
            json.dump(metadata, f, indent=2)

        print(f"\n✓ All artifacts saved to '{save_dir}/'")

    def train_all_models(self):
        """Train all models for the route optimization system"""
        print("\n" + "=" * 60)
        print("INTELLIGENT ROUTE OPTIMIZATION SYSTEM - TRAINING")
        print("=" * 60)

        self.load_and_preprocess_data()

        # Train all prediction models
        self.train_cost_prediction_model()
        self.train_duration_prediction_model()
        self.train_reliability_prediction_model()
        self.train_carbon_emission_model()
        self.train_route_classifier()

        # Save all models
        self.save_models()

        # Print summary

        print("TRAINING SUMMARY")
        print("=" * 60)
        for model_name, metrics in self.metrics.items():
            print(f"\n{model_name}:")
            for metric_name, value in metrics.items():
                print(f"  {metric_name}: {value:.4f}" if isinstance(value, float) else f"  {metric_name}: {value}")


        print(" TRAINING COMPLETED SUCCESSFULLY!")


        return self.models


if __name__ == "__main__":
    trainer = RouteOptimizationTrainer('enhanced_route_dataset.csv')
    trainer.train_all_models()