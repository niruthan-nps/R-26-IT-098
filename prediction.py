import pandas as pd
import numpy as np
import joblib
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import warnings

from utility import NumpyEncoder, GeographicData
from featureEng import FeatureEngineer

warnings.filterwarnings('ignore')


# Handle route predictions and optimizations

class RoutePredictor:


    def __init__(self, models_dir: str = 'models', dataset_path: str = 'enhanced_route_dataset.csv'):
        self.models_dir = models_dir
        self.models = {}
        self.feature_engineer = FeatureEngineer()
        self.geo_data = GeographicData()
        self.dataset = None

        # Load the dataset for reference
        if os.path.exists(dataset_path):
            self.dataset = pd.read_csv(dataset_path)
            print(f"✓ Loaded reference dataset with {len(self.dataset)} routes")

        self.load_models()


   # Load all trained models and preprocessor
    def load_models(self):

        print("\nLoading trained models...")

        model_files = ['cost_model.pkl', 'duration_model.pkl', 'reliability_model.pkl',
                       'carbon_model.pkl', 'route_classifier.pkl']

        for model_file in model_files:
            model_path = os.path.join(self.models_dir, model_file)
            if os.path.exists(model_path):
                model_name = model_file.replace('.pkl', '')
                self.models[model_name] = joblib.load(model_path)
                print(f"✓ Loaded {model_name}")
            else:
                print(f"⚠ Warning: {model_file} not found")

        # Load preprocessors
        scaler_path = os.path.join(self.models_dir, 'scaler.pkl')
        encoders_path = os.path.join(self.models_dir, 'encoders.pkl')
        features_path = os.path.join(self.models_dir, 'feature_cols.pkl')

        if os.path.exists(scaler_path):
            self.feature_engineer.scaler = joblib.load(scaler_path)
            print("✓ Loaded scaler")

        if os.path.exists(encoders_path):
            self.feature_engineer.encoders = joblib.load(encoders_path)
            print("✓ Loaded encoders")

        if os.path.exists(features_path):
            self.feature_engineer.feature_cols = joblib.load(features_path)
            print(f"✓ Loaded {len(self.feature_engineer.feature_cols)} feature columns")

    def get_route_options(self, transport_mode: str, origin_country: str,
                          destination_country: str) -> List[Dict]:
        """Get possible route options based on countries"""
        routes = []

        if transport_mode == "SHIP":
            origin_ports = self.geo_data.country_ports.get(origin_country, [])
            dest_ports = self.geo_data.country_ports.get(destination_country, [])
            vessel_types = ['Container Ship', 'Bulk Carrier', 'Tanker']

            for origin_port in origin_ports:
                for dest_port in dest_ports:
                    for vessel in vessel_types:
                        distance_km = self._calculate_distance(origin_country, destination_country)

                        routes.append({
                            'route_id': f"{transport_mode}_{origin_port}_{dest_port}_{vessel[:3]}",
                            'transport_mode': transport_mode,
                            'origin': origin_port,
                            'origin_country': origin_country,
                            'destination': dest_port,
                            'destination_country': destination_country,
                            'vessel_type': vessel,
                            'aircraft_type': None,
                            'distance_km': distance_km,
                            'season': self.geo_data.get_current_season()
                        })
        else:  # AIR
            origin_airports = self.geo_data.country_airports.get(origin_country, [])
            dest_airports = self.geo_data.country_airports.get(destination_country, [])
            aircraft_types = ['Boeing 777F', 'Boeing 747-8F', 'Airbus A330-200F']

            for origin_apt in origin_airports:
                for dest_apt in dest_airports:
                    for aircraft in aircraft_types:
                        distance_km = self._calculate_distance(origin_country, destination_country)

                        routes.append({
                            'route_id': f"{transport_mode}_{origin_apt}_{dest_apt}_{aircraft[:3]}",
                            'transport_mode': transport_mode,
                            'origin': origin_apt,
                            'origin_country': origin_country,
                            'destination': dest_apt,
                            'destination_country': destination_country,
                            'vessel_type': None,
                            'aircraft_type': aircraft,
                            'distance_km': distance_km,
                            'season': self.geo_data.get_current_season()
                        })

        return routes

    # Calculate distance between two countries
    def _calculate_distance(self, origin_country: str, destination_country: str) -> float:

        if origin_country in self.geo_data.country_coords and destination_country in self.geo_data.country_coords:
            lat1, lon1 = self.geo_data.country_coords[origin_country]['lat'], \
                self.geo_data.country_coords[origin_country]['lon']
            lat2, lon2 = self.geo_data.country_coords[destination_country]['lat'], \
                self.geo_data.country_coords[destination_country]['lon']
            return self.geo_data.haversine_distance(lat1, lon1, lat2, lon2)
        else:
            return np.random.uniform(500, 8000)

    # Predict metrics for a single route
    def predict_route_metrics(self, route_data: Dict) -> Dict:

        try:
            # Create feature dataframe
            df = pd.DataFrame([route_data])

            # Add temporal features
            df['timestamp'] = datetime.now()
            df['hour'] = df['timestamp'].dt.hour
            df['day_of_week'] = df['timestamp'].dt.dayofweek
            df['month'] = df['timestamp'].dt.month

            # Add climate features
            climate_features = self.feature_engineer.create_climate_features(route_data)
            for key, value in climate_features.items():
                df[key] = value

            # Encode categorical variables
            df = self.feature_engineer.encode_categorical_features(df, fit=False)

            # Prepare features
            available_features = [col for col in self.feature_engineer.feature_cols if col in df.columns]
            X = df[available_features].fillna(0)

            # Scale features
            if self.feature_engineer.scaler:
                X_scaled = self.feature_engineer.scaler.transform(X)
            else:
                X_scaled = X.values

            predictions = {}

            # Predict cost
            if 'cost_model' in self.models:
                predicted_cost = self.models['cost_model'].predict(X_scaled)[0]
                predictions['total_cost_usd'] = float(round(abs(predicted_cost), 2))
                predictions['cost_per_km_usd'] = float(
                    round(abs(predicted_cost) / max(route_data.get('distance_km', 1), 1), 2)
                )

            # Predict duration
            if 'duration_model' in self.models:
                predicted_duration = self.models['duration_model'].predict(X_scaled)[0]
                predictions['duration_hours'] = float(round(abs(predicted_duration), 2))
                predictions['duration_days'] = float(round(abs(predicted_duration) / 24, 2))

            # Predict reliability
            if 'reliability_model' in self.models:
                reliability = self.models['reliability_model'].predict(X_scaled)[0]
                predictions['reliability_score'] = float(round(max(0, min(1, reliability)), 3))
                predictions['delay_probability'] = float(round(1 - reliability, 3))

            # Predict carbon emissions
            if 'carbon_model' in self.models:
                carbon = self.models['carbon_model'].predict(X_scaled)[0]
                predictions['carbon_emissions_tons'] = float(round(max(0, carbon), 1))
                predictions['carbon_per_km_kg'] = float(
                    round((carbon * 1000) / max(route_data.get('distance_km', 1), 1), 2)
                )

            # Calculate eco score
            if 'carbon_emissions_tons' in predictions:
                carbon_norm = min(1, predictions['carbon_emissions_tons'] / 1000)
                predictions['eco_friendly_score'] = float(round(1 - carbon_norm, 3))

            return predictions

        except Exception as e:
            print(f" Prediction error: {str(e)}")
            # Return default predictions
            distance = route_data.get('distance_km', 1000)
            return {
                'total_cost_usd': round(distance * 2.5, 2),
                'cost_per_km_usd': 2.5,
                'duration_hours': round(distance / 50, 2),
                'duration_days': round(distance / 1200, 2),
                'reliability_score': 0.85,
                'delay_probability': 0.15,
                'carbon_emissions_tons': round(distance * 0.05, 1),
                'carbon_per_km_kg': 50,
                'eco_friendly_score': 0.7
            }

    def rank_routes(self, routes: List[Dict], priority: str) -> List[Dict]:
        """Rank routes based on optimization priority"""
        ranked_routes = []

        for route in routes:
            predictions = self.predict_route_metrics(route)
            route_info = {**route, **predictions}

            # Calculate score based on priority
            if priority == "cost":
                route_info['score'] = predictions.get('total_cost_usd', 0)
                route_info['score_normalized'] = 1 / (predictions.get('total_cost_usd', 1) + 1)
            elif priority == "time":
                route_info['score'] = predictions.get('duration_hours', 0)
                route_info['score_normalized'] = 1 / (predictions.get('duration_hours', 1) + 1)
            elif priority == "eco":
                route_info['score'] = predictions.get('carbon_emissions_tons', 0)
                route_info['score_normalized'] = 1 / (predictions.get('carbon_emissions_tons', 1) + 1)
            elif priority == "reliability":
                route_info['score'] = 1 - predictions.get('reliability_score', 0.8)
                route_info['score_normalized'] = predictions.get('reliability_score', 0.8)
            else:  # balanced
                cost_score = 1 / (predictions.get('total_cost_usd', 1) / 1000 + 1)
                time_score = 1 / (predictions.get('duration_hours', 1) + 1)
                eco_score = 1 / (predictions.get('carbon_emissions_tons', 1) + 1)
                reliability_score = predictions.get('reliability_score', 0.8)
                route_info['score'] = (cost_score * 0.3 + time_score * 0.3 +
                                       eco_score * 0.2 + reliability_score * 0.2)
                route_info['score_normalized'] = route_info['score']

            ranked_routes.append(route_info)

        # Sort by score (lower is better for cost/time/eco, higher for reliability)
        if priority in ["cost", "time", "eco"]:
            ranked_routes.sort(key=lambda x: x['score'])
        else:
            ranked_routes.sort(key=lambda x: x['score_normalized'], reverse=True)

        return ranked_routes
    # save optimization results to file"
    def save_results(self, routes: List[Dict], user_input: Dict, filename: str = 'optimization_results.json'):

        results = {
            'user_input': user_input,
            'timestamp': datetime.now().isoformat(),
            'routes': [
                {
                    'route_id': r.get('route_id'),
                    'origin': r.get('origin'),
                    'destination': r.get('destination'),
                    'distance_km': r.get('distance_km'),
                    'duration_hours': r.get('duration_hours'),
                    'total_cost_usd': r.get('total_cost_usd'),
                    'carbon_emissions_tons': r.get('carbon_emissions_tons'),
                    'reliability_score': r.get('reliability_score'),
                    'score': r.get('score')
                }
                for r in routes[:10]
            ]
        }

        with open(filename, 'w') as f:
            json.dump(results, f, indent=2, cls=NumpyEncoder)

        print(f"\n✓ Results saved to {filename}")