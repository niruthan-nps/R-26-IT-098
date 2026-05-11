import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from typing import List, Tuple, Dict, Optional
import warnings

warnings.filterwarnings('ignore')

# Handle feature engineering and preprocessing"
class FeatureEngineer:


    def __init__(self):
        self.scaler = None
        self.encoders = {}
        self.feature_cols = None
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
        self.categorical_cols = ['transport_mode', 'origin', 'destination', 'vessel_type',
                                 'aircraft_type', 'season', 'climate_risk_level']


  # Add temporal features from timestam
    def add_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()

        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['hour'] = df['timestamp'].dt.hour
            df['day_of_week'] = df['timestamp'].dt.dayofweek
            df['month'] = df['timestamp'].dt.month
        else:
            # Add synthetic temporal features
            np.random.seed(42)
            df['hour'] = np.random.randint(0, 24, len(df))
            df['day_of_week'] = np.random.randint(0, 7, len(df))
            df['month'] = np.random.randint(1, 13, len(df))

        return df

    # Encode categorical variables
    def encode_categorical_features(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:

        df = df.copy()

        for col in self.categorical_cols:
            if col in df.columns:
                if fit:
                    self.encoders[col] = LabelEncoder()
                    df[col] = df[col].fillna('UNKNOWN')
                    df[f'{col}_encoded'] = self.encoders[col].fit_transform(df[col].astype(str))
                else:
                    if col in self.encoders:
                        df[col] = df[col].fillna('UNKNOWN')
                        df[f'{col}_encoded'] = self.encoders[col].transform(df[col].astype(str))
                    else:
                        df[f'{col}_encoded'] = 0

        return df

    # Prepare feature matrix for training/prediction
    def prepare_features(self, df: pd.DataFrame, fit_scaler: bool = True) -> np.ndarray:

        # Add encoded categorical features
        encoded_cols = [f'{col}_encoded' for col in self.categorical_cols if f'{col}_encoded' in df.columns]
        self.feature_cols = [col for col in self.base_features + encoded_cols if col in df.columns]

        # Remove columns with all NaN values
        self.feature_cols = [col for col in self.feature_cols if df[col].notna().any()]

        X = df[self.feature_cols].copy()

        # Handle missing values
        X = X.fillna(X.median() if len(X) > 0 else 0)

        # Scale features
        if fit_scaler:
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
        else:
            if self.scaler is not None:
                X_scaled = self.scaler.transform(X)
            else:
                X_scaled = X.values

        return X_scaled

    # Create climate features based on route data
    def create_climate_features(self, route_data: Dict) -> Dict:

        features = {}

        season = route_data.get('season', 'Spring')
        if season == 'Winter':
            features['climate_wave_height_m'] = 2.5
            features['climate_wind_speed_knots'] = 25
            features['climate_turbulence_index'] = 1.5
            features['climate_ice_risk_percent'] = 30
            features['climate_fog_risk_percent'] = 40
        elif season == 'Summer':
            features['climate_wave_height_m'] = 1.2
            features['climate_wind_speed_knots'] = 12
            features['climate_turbulence_index'] = 0.8
            features['climate_ice_risk_percent'] = 5
            features['climate_fog_risk_percent'] = 20
        else:  # Spring/Fall
            features['climate_wave_height_m'] = 1.8
            features['climate_wind_speed_knots'] = 18
            features['climate_turbulence_index'] = 1.0
            features['climate_ice_risk_percent'] = 15
            features['climate_fog_risk_percent'] = 30

        # Default values
        features.update({
            'climate_hurricane_risk_percent': 10,
            'climate_visibility_km': 10,
            'climate_thunderstorm_risk_percent': 20,
            'climate_icing_risk_percent': 15,
            'climate_jet_stream_strength_knots': 50,
            'congestion_index_origin': 0.6,
            'congestion_index_dest': 0.6,
            'traffic_index_origin': 0.6,
            'traffic_index_dest': 0.6
        })

        return features

    def get_feature_names(self) -> List[str]:

        return self.feature_cols if self.feature_cols else []