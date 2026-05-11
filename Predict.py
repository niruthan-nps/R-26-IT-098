"""
Predict.py - Fixed version that uses historical average properly
"""

import os
import argparse
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import joblib


# Fixed inventory predictor that respects historical average input
class FixedInventoryPredictor:


    def __init__(self, model_dir: str = 'models'):
        self.model_dir = model_dir
        self.model = None
        self.preprocessor = None
        self.metadata = None

# Load trained model
    def load_model(self, model_type: str = 'randomforest'):


        print("LOADING TRAINED MODEL")
        model_path = os.path.join(self.model_dir, f'{model_type}_model.pkl')
        preprocessor_path = os.path.join(self.model_dir, 'preprocessor.pkl')
        metadata_path = os.path.join(self.model_dir, 'training_metadata.pkl')

        self.model = joblib.load(model_path)
        self.preprocessor = joblib.load(preprocessor_path)

        if os.path.exists(metadata_path):
            self.metadata = joblib.load(metadata_path)
            print(f"\nModel Information:")
            print(f"  Model Type: {self.metadata.get('model_type', 'Unknown')}")
            print(f"  Test R²: {self.metadata.get('test_metrics', {}).get('R2', 0):.4f}")
            print(f"  Test RMSE: {self.metadata.get('test_metrics', {}).get('RMSE', 0):.2f}")

        print("\n Model loaded successfully")


    #  Make prediction using historical average sales
    def predict_with_historical_avg(self, historical_avg_sales: float,
                                    current_stock: int,
                                    days_ahead: int = 30) -> dict:
        today = datetime.now()

        # Build feature dictionary with REAL historical values
        feature_dict = {
            'product_id': 1,  # Generic product ID
            'category': 'Generic',
            'month': today.month,
            'day_of_week': today.weekday(),
            'quarter': (today.month - 1) // 3 + 1,
            'week_of_year': today.isocalendar()[1],
            'is_weekend': 1 if today.weekday() >= 5 else 0,
            'price': 5.00,  # Average price
            'promotion': 0,
        }

        for lag in [1, 7, 14, 30]:
            feature_dict[f'sales_lag_{lag}'] = historical_avg_sales

        for window in [7, 14, 30]:
            feature_dict[f'sales_rolling_mean_{window}'] = historical_avg_sales
            feature_dict[f'sales_rolling_std_{window}'] = historical_avg_sales * 0.2  # Assume 20% variation
            feature_dict[f'sales_rolling_max_{window}'] = historical_avg_sales * 1.5
            feature_dict[f'sales_rolling_min_{window}'] = historical_avg_sales * 0.5

        # Create DataFrame
        df = pd.DataFrame([feature_dict])

        # Prepare data using preprocessor
        if hasattr(self.preprocessor, 'prepare_prediction_data'):
            X = self.preprocessor.prepare_prediction_data(df)
        else:
            X = df.copy()
            # Encode categorical variables
            X['category_encoded'] = X['category'].astype('category').cat.codes
            X = X.drop('category', axis=1)

        # Make prediction
        daily_prediction = self.model.predict(X)[0]
        daily_prediction = max(historical_avg_sales * 0.5,  # At least 50% of historical
                               min(daily_prediction, historical_avg_sales * 1.5))  # At most 150%


        daily_forecast = []
        for day in range(days_ahead):

            day_of_week = (today + timedelta(days=day)).weekday()
            weekend_factor = 1.1 if day_of_week >= 5 else 1.0

            # Add some random variation
            variation = np.random.normal(1.0, 0.1)

            daily_value = daily_prediction * weekend_factor * variation
            daily_value = max(historical_avg_sales * 0.3,
                              min(daily_value, historical_avg_sales * 2.0))
            daily_forecast.append(daily_value)

        daily_forecast = np.array(daily_forecast)

        # Calculate cumulative demand
        cumulative_demand = np.cumsum(daily_forecast)


        stock_levels = []
        remaining_stock = current_stock
        for demand in daily_forecast:
            remaining_stock -= demand
            stock_levels.append(max(0, remaining_stock))

        # Calculate predictions
        total_demand = np.sum(daily_forecast)
        safety_buffer = 1.5
        required_stock = total_demand * safety_buffer
        reorder_quantity = max(0, required_stock - current_stock)


        days_until_stockout = days_ahead
        for i, stock in enumerate(stock_levels):
            if stock <= 0:
                days_until_stockout = i + 1
                break

        # Risk level based on days of coverage
        if days_until_stockout <= 3:
            risk_level = "CRITICAL"
        elif days_until_stockout <= 7:
            risk_level = "HIGH"
        elif days_until_stockout <= 14:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        return {
            'daily_prediction': round(daily_prediction, 2),
            'total_demand': round(total_demand, 0),
            'required_stock': round(required_stock, 0),
            'reorder_quantity': round(reorder_quantity, 0),
            'days_until_stockout': days_until_stockout,
            'risk_level': risk_level,
            'daily_forecast': daily_forecast,
            'cumulative_demand': cumulative_demand,
            'stock_levels': stock_levels,
            'forecast_dates': [today + timedelta(days=i) for i in range(days_ahead)]
        }


def main():
    parser = argparse.ArgumentParser(description='Make Inventory Predictions')
    parser.add_argument('--mode', type=str, default='interactive',
                        choices=['interactive', 'batch'],
                        help='Prediction mode')
    parser.add_argument('--model-dir', type=str, default='models',
                        help='Directory containing trained models')

    args = parser.parse_args()

    if args.mode == 'interactive':
        # Import plot function only when needed
        from plot import plot_forecast
        interactive_mode(plot_forecast)
    else:
        print("Batch mode coming soon...")
        from plot import plot_forecast
        interactive_mode(plot_forecast)

# Interactive prediction mode that RESPECTS user input
def interactive_mode(plot_function):


    print("INVENTORY PREDICTION ")

    predictor = FixedInventoryPredictor()
    predictor.load_model()

    print("NOTE: The prediction will use your historical average input!")


    while True:
        print("Enter prediction details (or 'q' to quit):")

        # Get current stock
        stock_input = input("Current Stock (units): ").strip()
        if stock_input.lower() == 'q':
            break

        try:
            current_stock = int(stock_input)
        except ValueError:
            print(" Please enter a valid number")
            continue

        # Get historical average (THIS WILL NOW BE USED!)
        avg_input = input("Historical Average Daily Sales (units/day): ").strip()
        try:
            historical_avg = float(avg_input)
        except ValueError:
            print(" Please enter a valid number")
            continue

        # Get days ahead
        days_input = input("Forecast days ahead (default 30): ").strip()
        days_ahead = int(days_input) if days_input else 30

        # Make prediction USING the historical average
        print("\n" + "=" * 80)
        print("PREDICTION RESULT")
        print("=" * 80)

        result = predictor.predict_with_historical_avg(
            historical_avg_sales=historical_avg,
            current_stock=current_stock,
            days_ahead=days_ahead
        )

        # Display results
        print(f"\n{'=' * 80}")
        print(f"Input Parameters:")
        print(f"  Historical Average Daily Sales: {historical_avg:>10.2f} units/day")
        print(f"  Current Stock:                   {current_stock:>10} units")
        print(f"  Forecast Period:                 {days_ahead:>10} days")
        print(f"\nPrediction Results:")
        print(f"  Predicted Daily Sales:           {result['daily_prediction']:>10.2f} units/day")
        print(f"  Total Demand ({days_ahead}d):    {result['total_demand']:>10.0f} units")
        print(f"  Required Stock (+50% buffer):    {result['required_stock']:>10.0f} units")
        print(f"  Reorder Quantity:                {result['reorder_quantity']:>10.0f} units")
        print(f"  Days Until Stockout:             {result['days_until_stockout']:>10} days")
        print(f"  Risk Level:                      {result['risk_level']:>10}")
        print(f"{'=' * 80}")

        # Recommendations
        print("\n RECOMMENDATIONS:")
        if result['risk_level'] == 'CRITICAL':
            print("   URGENT: Order immediately! Stock will run out in < 3 days")
        elif result['risk_level'] == 'HIGH':
            print("   HIGH PRIORITY: Order within 2-3 days")
        elif result['risk_level'] == 'MEDIUM':
            print("   MEDIUM: Plan reorder within a week")
        else:
            print("   LOW: Stock levels are adequate")

        if result['reorder_quantity'] > 0:
            print(f"  → Order {result['reorder_quantity']:.0f} units")

            # Show order frequency suggestion
            if result['days_until_stockout'] > 0:
                order_frequency = result['days_until_stockout'] // 2
                print(f"  → Consider ordering every {max(1, order_frequency)} days")

        # Auto-generate and show plot (no prompt)
        print("\n" + "-" * 80)
        print(" Generating forecast plot...")
        plot_file = plot_function(result, current_stock, historical_avg, show_plot=True)
        print(f" Plot displayed and saved as: {plot_file}")

        # Continue?
        print("\n" + "-" * 80)
        continue_input = input("Make another prediction? (y/n): ").strip().lower()
        if continue_input != 'y':
            break




if __name__ == "__main__":
    main()