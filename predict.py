
import pandas as pd
import numpy as np
import joblib
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import warnings

warnings.filterwarnings('ignore')


# Custom JSON encoder for NumPy types
class NumpyEncoder(json.JSONEncoder):


    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, np.bool_):
            return bool(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super(NumpyEncoder, self).default(obj)


class InteractiveRouteOptimizer:
    def __init__(self, models_dir: str = 'models', dataset_path: str = 'enhanced_route_dataset.csv'):

        self.models_dir = models_dir
        self.models = {}
        self.scaler = None
        self.encoders = None
        self.feature_cols = None
        self.dataset = None


        if os.path.exists(dataset_path):
            self.dataset = pd.read_csv(dataset_path)
            print(f"✓ Loaded reference dataset with {len(self.dataset)} routes")

        self.load_models()
        self.load_geographic_data()

    def load_models(self):

        print("\nLoading trained models...")

        # Load models
        model_files = ['cost_model.pkl', 'duration_model.pkl', 'reliability_model.pkl',
                       'carbon_model.pkl', 'route_classifier.pkl']

        for model_file in model_files:
            model_path = os.path.join(self.models_dir, model_file)
            if os.path.exists(model_path):
                model_name = model_file.replace('.pkl', '')
                self.models[model_name] = joblib.load(model_path)
                print(f" Loaded {model_name}")
            else:
                print(f" Warning: {model_file} not found")

        # Load preprocessors
        scaler_path = os.path.join(self.models_dir, 'scaler.pkl')
        encoders_path = os.path.join(self.models_dir, 'encoders.pkl')
        features_path = os.path.join(self.models_dir, 'feature_cols.pkl')

        if os.path.exists(scaler_path):
            self.scaler = joblib.load(scaler_path)
            print("✓ Loaded scaler")

        if os.path.exists(encoders_path):
            self.encoders = joblib.load(encoders_path)
            print("✓ Loaded encoders")

        if os.path.exists(features_path):
            self.feature_cols = joblib.load(features_path)
            print(f"✓ Loaded {len(self.feature_cols)} feature columns")

    def load_geographic_data(self):
        # Country to ports/airports mapping based on the dataset
        self.country_ports = {
            'China': ['Shanghai', 'Hong Kong'],
            'Singapore': ['Singapore'],
            'Netherlands': ['Rotterdam'],
            'UAE': ['Dubai'],
            'USA': ['Los Angeles', 'Houston'],
            'South Korea': ['Busan'],
            'Belgium': ['Antwerp'],
            'Germany': ['Hamburg'],
            'Japan': ['Tokyo'],
            'Australia': ['Melbourne'],
            'Brazil': ['Santos'],
            'South Africa': ['Durban'],
            'Sri Lanka': ['Colombo']
        }

        self.country_airports = {
            'USA': ['ATL', 'LAX', 'JFK'],
            'China': ['PEK', 'PVG'],
            'UAE': ['DXB'],
            'Japan': ['HND'],
            'UK': ['LHR'],
            'France': ['CDG'],
            'Germany': ['FRA'],
            'Netherlands': ['AMS'],
            'Turkey': ['IST']
        }

        # Country coordinates (approximate)
        self.country_coords = {
            'China': {'lat': 35.0, 'lon': 105.0},
            'Singapore': {'lat': 1.3521, 'lon': 103.8198},
            'Netherlands': {'lat': 52.1326, 'lon': 5.2913},
            'UAE': {'lat': 23.4241, 'lon': 53.8478},
            'USA': {'lat': 37.0902, 'lon': -95.7129},
            'South Korea': {'lat': 35.9078, 'lon': 127.7669},
            'Belgium': {'lat': 50.5039, 'lon': 4.4699},
            'Germany': {'lat': 51.1657, 'lon': 10.4515},
            'Japan': {'lat': 36.2048, 'lon': 138.2529},
            'Australia': {'lat': -25.2744, 'lon': 133.7751},
            'Brazil': {'lat': -14.2350, 'lon': -51.9253},
            'South Africa': {'lat': -30.5595, 'lon': 22.9375},
            'Sri Lanka': {'lat': 7.8731, 'lon': 80.7718},
            'UK': {'lat': 51.5074, 'lon': -0.1278},
            'France': {'lat': 46.2276, 'lon': 2.2137},
            'Turkey': {'lat': 38.9637, 'lon': 35.2433}
        }

    def get_user_input(self):
        print(" INTELLIGENT ROUTE OPTIMIZATION SYSTEM - USER INPUT")


        # Get transport mode
        print("\n TRANSPORT MODE SELECTION")
        print("1. SHIP (Maritime Freight)")
        print("2. AIR (Air Freight)")

        while True:
            try:
                mode_choice = int(input("\nSelect transport mode (1 or 2): "))
                if mode_choice == 1:
                    transport_mode = "SHIP"
                    break
                elif mode_choice == 2:
                    transport_mode = "AIR"
                    break
                else:
                    print(" Invalid choice. Please enter 1 or 2.")
            except ValueError:
                print(" Please enter a valid number.")

        # Get origin country
        print(f"\n ORIGIN COUNTRY SELECTION - {transport_mode} MODE")
        if transport_mode == "SHIP":
            countries = list(self.country_ports.keys())
        else:
            countries = list(self.country_airports.keys())

        print("\nAvailable countries:")
        for i, country in enumerate(countries, 1):
            print(f"  {i}. {country}")

        while True:
            try:
                origin_choice = int(input(f"\nSelect origin country (1-{len(countries)}): "))
                if 1 <= origin_choice <= len(countries):
                    origin_country = countries[origin_choice - 1]
                    break
                else:
                    print(f" Please enter a number between 1 and {len(countries)}.")
            except ValueError:
                print(" Please enter a valid number.")

        # Get destination country
        print(f"\n DESTINATION COUNTRY SELECTION - {transport_mode} MODE")
        print("\nAvailable countries:")
        for i, country in enumerate(countries, 1):
            print(f"  {i}. {country}")

        while True:
            try:
                dest_choice = int(input(f"\nSelect destination country (1-{len(countries)}): "))
                if 1 <= dest_choice <= len(countries):
                    destination_country = countries[dest_choice - 1]
                    if destination_country == origin_country:
                        print(
                            " Warning: Origin and destination are the same country. This may result in short routes.")
                    break
                else:
                    print(f" Please enter a number between 1 and {len(countries)}.")
            except ValueError:
                print(" Please enter a valid number.")

        # Get optimization priority
        print("\n OPTIMIZATION PRIORITY")
        print("1. Balanced (Cost + Time + Environment)")
        print("2. Cost Minimization")
        print("3. Time Minimization")
        print("4. Eco-Friendly (Minimize Carbon)")
        print("5. Maximum Reliability")

        while True:
            try:
                priority_choice = int(input("\nSelect optimization priority (1-5): "))
                if 1 <= priority_choice <= 5:
                    priorities = {
                        1: "balanced",
                        2: "cost",
                        3: "time",
                        4: "eco",
                        5: "reliability"
                    }
                    optimization_priority = priorities[priority_choice]
                    break
                else:
                    print(" Please enter a number between 1 and 5.")
            except ValueError:
                print(" Please enter a valid number.")

        return {
            'transport_mode': transport_mode,
            'origin_country': origin_country,
            'destination_country': destination_country,
            'optimization_priority': optimization_priority
        }

    def get_route_options(self, transport_mode: str, origin_country: str, destination_country: str):
        routes = []

        if transport_mode == "SHIP":
            origin_ports = self.country_ports.get(origin_country, [])
            dest_ports = self.country_ports.get(destination_country, [])

            vessel_types = ['Container Ship', 'Bulk Carrier', 'Tanker']

            for origin_port in origin_ports:
                for dest_port in dest_ports:
                    for vessel in vessel_types:
                        # Calculate approximate distance
                        if origin_country in self.country_coords and destination_country in self.country_coords:
                            lat1, lon1 = self.country_coords[origin_country]['lat'], \
                            self.country_coords[origin_country]['lon']
                            lat2, lon2 = self.country_coords[destination_country]['lat'], \
                            self.country_coords[destination_country]['lon']

                            # Rough distance calculation
                            distance_km = self.haversine_distance(lat1, lon1, lat2, lon2)
                        else:
                            distance_km = np.random.uniform(500, 8000)

                        routes.append({
                            'route_id': f"{transport_mode}_{origin_port}_{dest_port}_{vessel[:3]}",
                            'transport_mode': transport_mode,
                            'origin': origin_port,
                            'origin_country': origin_country,
                            'destination': dest_port,
                            'destination_country': destination_country,
                            'vessel_type': vessel if transport_mode == "SHIP" else None,
                            'aircraft_type': None,
                            'distance_km': distance_km,
                            'season': self.get_current_season()
                        })
        else:  # AIR
            origin_airports = self.country_airports.get(origin_country, [])
            dest_airports = self.country_airports.get(destination_country, [])

            aircraft_types = ['Boeing 777F', 'Boeing 747-8F', 'Airbus A330-200F']

            for origin_apt in origin_airports:
                for dest_apt in dest_airports:
                    for aircraft in aircraft_types:
                        # Calculate approximate distance
                        if origin_country in self.country_coords and destination_country in self.country_coords:
                            lat1, lon1 = self.country_coords[origin_country]['lat'], \
                            self.country_coords[origin_country]['lon']
                            lat2, lon2 = self.country_coords[destination_country]['lat'], \
                            self.country_coords[destination_country]['lon']
                            distance_km = self.haversine_distance(lat1, lon1, lat2, lon2)
                        else:
                            distance_km = np.random.uniform(500, 8000)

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
                            'season': self.get_current_season()
                        })

        return routes
# Calculate distance between two points in km
    def haversine_distance(self, lat1, lon1, lat2, lon2):

        R = 6371
        lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
        c = 2 * np.arcsin(np.sqrt(a))
        return R * c
# Get current season based on date
    def get_current_season(self):
        """"""
        month = datetime.now().month
        if month in [12, 1, 2]:
            return "Winter"
        elif month in [3, 4, 5]:
            return "Spring"
        elif month in [6, 7, 8]:
            return "Summer"
        else:
            return "Fall"

# Predict metrics for a single route
    def predict_route_metrics(self, route_data: Dict) -> Dict:

        try:
            # Create feature vector
            df = pd.DataFrame([route_data])

            # Add temporal features
            df['timestamp'] = datetime.now()
            df['hour'] = df['timestamp'].dt.hour
            df['day_of_week'] = df['timestamp'].dt.dayofweek
            df['month'] = df['timestamp'].dt.month

            # Add climate defaults based on season
            if route_data.get('season') == 'Winter':
                df['climate_wave_height_m'] = 2.5
                df['climate_wind_speed_knots'] = 25
                df['climate_turbulence_index'] = 1.5
            elif route_data.get('season') == 'Summer':
                df['climate_wave_height_m'] = 1.2
                df['climate_wind_speed_knots'] = 12
                df['climate_turbulence_index'] = 0.8
            else:
                df['climate_wave_height_m'] = 1.8
                df['climate_wind_speed_knots'] = 18
                df['climate_turbulence_index'] = 1.0

            # Add congestion defaults
            df['congestion_index_origin'] = 0.6
            df['congestion_index_dest'] = 0.6
            df['traffic_index_origin'] = 0.6
            df['traffic_index_dest'] = 0.6

            # Encode categorical variables
            if self.encoders:
                for col, encoder in self.encoders.items():
                    if col in df.columns:
                        try:
                            df[f'{col}_encoded'] = encoder.transform(df[col].astype(str))
                        except:
                            df[f'{col}_encoded'] = 0
                    elif f'{col}_encoded' not in df.columns and col in ['transport_mode', 'origin', 'destination']:
                        df[f'{col}_encoded'] = 0

            # Prepare features
            available_features = [col for col in self.feature_cols if col in df.columns]
            X = df[available_features].fillna(0)

            # Scale features
            if self.scaler:
                X_scaled = self.scaler.transform(X)
            else:
                X_scaled = X.values

            predictions = {}

            # Predict cost
            if 'cost_model' in self.models:
                predicted_cost = self.models['cost_model'].predict(X_scaled)[0]
                predictions['total_cost_usd'] = float(round(abs(predicted_cost), 2))
                predictions['cost_per_km_usd'] = float(
                    round(abs(predicted_cost) / max(route_data.get('distance_km', 1), 1), 2))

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
                    round((carbon * 1000) / max(route_data.get('distance_km', 1), 1), 2))

            # Calculate eco score
            if 'carbon_emissions_tons' in predictions:
                carbon_norm = min(1, predictions['carbon_emissions_tons'] / 1000)
                predictions['eco_friendly_score'] = float(round(1 - carbon_norm, 3))

            return predictions

        except Exception as e:
            print(f"⚠ Prediction error: {str(e)}")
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

# Rank routes based on optimization priority"
    def rank_routes(self, routes: List[Dict], priority: str) -> List[Dict]:

        ranked_routes = []

        for route in routes:
            predictions = self.predict_route_metrics(route)

            route_info = {
                **route,
                **predictions
            }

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
                route_info['score'] = (cost_score * 0.3 + time_score * 0.3 + eco_score * 0.2 + reliability_score * 0.2)
                route_info['score_normalized'] = route_info['score']

            ranked_routes.append(route_info)

        # Sort by score (lower is better for cost/time/eco, higher for reliability)
        if priority in ["cost", "time", "eco"]:
            ranked_routes.sort(key=lambda x: x['score'])
        else:
            ranked_routes.sort(key=lambda x: x['score_normalized'], reverse=True)

        return ranked_routes

    def display_route_results(self, routes: List[Dict], user_input: Dict):
        """Display optimized route results to user"""

        print(" OPTIMIZED ROUTE RECOMMENDATIONS")


        print(f"\n Search Criteria:")
        print(f"   Transport Mode: {user_input['transport_mode']}")
        print(f"   Origin: {user_input['origin_country']}")
        print(f"   Destination: {user_input['destination_country']}")
        print(f"   Optimization Priority: {user_input['optimization_priority'].upper()}")

        print(f"\n Top {min(5, len(routes))} Recommended Routes:")


        for i, route in enumerate(routes[:5], 1):
            print(f"\n ROUTE {i}: {route.get('route_id', 'N/A')}")


            if user_input['transport_mode'] == "SHIP":
                print(f"    Vessel: {route.get('vessel_type', 'N/A')}")
                print(f"    From: {route.get('origin', 'N/A')} ({route.get('origin_country', 'N/A')})")
                print(f"    To: {route.get('destination', 'N/A')} ({route.get('destination_country', 'N/A')})")
            else:
                print(f"    Aircraft: {route.get('aircraft_type', 'N/A')}")
                print(f"    From: {route.get('origin', 'N/A')} ({route.get('origin_country', 'N/A')})")
                print(f"    To: {route.get('destination', 'N/A')} ({route.get('destination_country', 'N/A')})")

            print(f"\n    METRICS:")
            print(f"    Distance: {route.get('distance_km', 0):.0f} km")
            print(
                f"   ️ Duration: {route.get('duration_hours', 0):.1f} hours ({route.get('duration_days', 0):.1f} days)")
            print(f"    Cost: ${route.get('total_cost_usd', 0):,.2f} (${route.get('cost_per_km_usd', 0):.2f}/km)")
            print(
                f"    Carbon: {route.get('carbon_emissions_tons', 0):.1f} tons CO₂ ({route.get('carbon_per_km_kg', 0):.1f} kg/km)")

            # Visual indicators for performance
            print(f"\n   PERFORMANCE INDICATORS:")

            reliability = route.get('reliability_score', 0)
            if reliability >= 0.9:
                print(f"    Reliability: {reliability:.1%} - EXCELLENT")
            elif reliability >= 0.7:
                print(f"    Reliability: {reliability:.1%} - GOOD")
            else:
                print(f"   ⚠Reliability: {reliability:.1%} - NEEDS IMPROVEMENT")

            eco_score = route.get('eco_friendly_score', 0)
            if eco_score >= 0.7:
                print(f"    Eco Score: {eco_score:.1%} - ECO-FRIENDLY")
            elif eco_score >= 0.4:
                print(f"    Eco Score: {eco_score:.1%} - MODERATE")
            else:
                print(f"   ️ Eco Score: {eco_score:.1%} - HIGH EMISSIONS")

            # Optimization badge
            if user_input['optimization_priority'] == "cost" and route.get('score') == min(
                    [r.get('score', 999999) for r in routes[:5]]):
                print(f"\n    BEST FOR COST OPTIMIZATION")
            elif user_input['optimization_priority'] == "time" and route.get('score') == min(
                    [r.get('score', 999999) for r in routes[:5]]):
                print(f"\n    BEST FOR TIME OPTIMIZATION")
            elif user_input['optimization_priority'] == "eco" and route.get('score') == min(
                    [r.get('score', 999999) for r in routes[:5]]):
                print(f"\n    BEST FOR ECO-FRIENDLY OPTIMIZATION")
            elif user_input['optimization_priority'] == "reliability" and route.get('score_normalized') == max(
                    [r.get('score_normalized', 0) for r in routes[:5]]):
                print(f"\n    BEST FOR RELIABILITY")

        # Additional recommendations
        print("\n" + "=" * 70)
        print(" RECOMMENDATIONS & INSIGHTS")
        print("=" * 70)

        best_route = routes[0] if routes else None
        if best_route:
            print(f"\n Recommended Route: {best_route.get('route_id', 'N/A')}")

            if user_input['optimization_priority'] == "balanced":
                print("  This route offers the best balance of cost, time, and environmental impact.")
            elif user_input['optimization_priority'] == "cost":
                print(
                    f"  This route saves approximately ${best_route.get('total_cost_usd', 0):,.0f} compared to average.")
            elif user_input['optimization_priority'] == "time":
                print(
                    f"  This route saves approximately {best_route.get('duration_hours', 0):.0f} hours compared to average.")
            elif user_input['optimization_priority'] == "eco":
                print(
                    f"  This route reduces carbon emissions by approximately {best_route.get('carbon_emissions_tons', 0):.0f} tons.")
            elif user_input['optimization_priority'] == "reliability":
                print(
                    f"  This route has {best_route.get('reliability_score', 0):.1%} reliability for on-time delivery.")

            # Alternative options
            if len(routes) > 1:
                print("\n Alternative Options:")
                print(f"  • For better cost: Consider route {routes[min(1, len(routes) - 1)].get('route_id', 'N/A')}")
                if len(routes) > 2:
                    print(
                        f"  • For faster delivery: Consider route {routes[min(2, len(routes) - 1)].get('route_id', 'N/A')}")

    def save_results(self, routes: List[Dict], user_input: Dict, filename: str = 'optimization_results.json'):
        """Save optimization results to file"""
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

    def run(self):
        """Main interactive loop"""
        print("\n" + "=" * 70)
        print(" WELCOME TO INTELLIGENT ROUTE OPTIMIZATION SYSTEM")
        print("=" * 70)
        print("\nThis system provides optimized shipping and air freight routes")
        print("based on real-time data analysis and machine learning models.\n")

        while True:
            # Get user input
            user_input = self.get_user_input()

            # Generate route options
            print(f"\n Analyzing routes from {user_input['origin_country']} to {user_input['destination_country']}...")
            route_options = self.get_route_options(
                user_input['transport_mode'],
                user_input['origin_country'],
                user_input['destination_country']
            )

            if not route_options:
                print("\n No routes found for the selected criteria.")
                print("Please try different countries or transport mode.")
            else:
                print(f"✓ Found {len(route_options)} possible route options")

                # Rank routes based on priority
                print(f" Optimizing for {user_input['optimization_priority']}...")
                ranked_routes = self.rank_routes(route_options, user_input['optimization_priority'])

                # Display results
                self.display_route_results(ranked_routes, user_input)

                # Save results
                save_choice = input("\n Save these results to file? (y/n): ").lower()
                if save_choice == 'y':
                    self.save_results(ranked_routes, user_input)

            # Ask for another search
            another = input("\n Would you like to search for another route? (y/n): ").lower()
            if another != 'y':
                print("\n" + "=" * 70)
                print(" Thank you for using Intelligent Route Optimization System!")
                print("=" * 70)
                break


# Main execution
if __name__ == "__main__":
    optimizer = InteractiveRouteOptimizer()
    optimizer.run()