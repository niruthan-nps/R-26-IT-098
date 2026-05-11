"""
Prediction Module
================
"""

import pandas as pd
import numpy as np
import pickle
from datetime import datetime
from pathlib import Path

import config
from data_loader import DataLoader
from models import get_model

# Make fraud predictions"
class FraudPredictor:


    def __init__(self, model_path=None):
        self.model_path = model_path or config.BEST_MODEL_PATH
        self.model = None

    # Load trained model
    def load_model(self):

        print("Loading model...")

        if not Path(self.model_path).exists():
            raise FileNotFoundError(f"Model not found. Run 'python train_model.py' first.")

        with open(self.model_path, 'rb') as f:
            model_data = pickle.load(f)

        model = get_model('random_forest')
        model.model = model_data['model']
        model.scaler = model_data['scaler']
        model.model_name = model_data['model_name']
        model.is_fitted = model_data['is_fitted']
        model.feature_names = model_data.get('feature_names')

        self.model = model
        print("✓ Model ready")
        return self.model

    # Simple 5-question prediction
    def predict_simple(self):



        print("   SUPPLIER FRAUD RISK CHECKER")



        try:

            print("\n1. QUALITY SCORE (0-100)")
            print("   Good: 90+  |  Average: 70-89  |  Poor: Below 70")
            quality = self._get_number("   Enter score: ", 0, 100)


            print("\n2. DELIVERY DELAY (days)")
            print("   On time: 0  |  Slight: 1-5  |  Late: 6+")
            delay = self._get_number("   Enter delay days: ", 0, None)


            print("\n3. ORDER ACCURACY (%)")
            print("   Excellent: 95-100  |  Good: 80-94  |  Poor: Below 80")
            accuracy = self._get_number("   Enter accuracy %: ", 0, 100)


            print("\n4. QUALITY ISSUES (%)")
            print("   Rare: 0-10  |  Some: 11-30  |  Frequent: 31-100")
            quality_issues = self._get_number("   Enter % with issues: ", 0, 100)

            print("\n5. PRICE LEVEL")
            print("   1 = Below average (Good)")
            print("   2 = Average (Market)")
            print("   3 = Above average (Expensive)")
            price = self._get_choice("   Choose 1, 2, or 3: ", [1, 2, 3])

            print("\n" + "-" * 60)
            print("ANALYZING...")
            print("-" * 60)

            # Calculate features
            quality_issue_rate = quality_issues / 100
            delay_issue_rate = 0.2 if delay > 5 else (0.05 if delay <= 1 else 0.1)
            quantity_issue_rate = 0.3 if accuracy < 80 else (0.1 if accuracy < 95 else 0.05)

            if price == 3:
                unit_price_mean = 150
            elif price == 2:
                unit_price_mean = 100
            else:
                unit_price_mean = 70

            issue_rate = (quality_issue_rate + delay_issue_rate + quantity_issue_rate) / 3
            risk_score = config.calculate_risk_score(quality, delay, accuracy, issue_rate)

            # Create features
            features = {
                'quality_score_mean': quality,
                'quality_score_std': 10,
                'quality_score_min': quality - 15,
                'quality_score_max': quality + 10,
                'delivery_delay_days_mean': delay,
                'delivery_delay_days_max': delay + 5,
                'delivery_delay_days_std': delay * 0.3,
                'delivery_delay_days_median': delay,
                'unit_price_mean': unit_price_mean,
                'unit_price_std': unit_price_mean * 0.1,
                'unit_price_min': unit_price_mean * 0.9,
                'unit_price_max': unit_price_mean * 1.1,
                'products_offered_max': 20,
                'products_offered_mean': 20,
                'has_quality_issue_sum': int(quality_issue_rate * 20),
                'has_quality_issue_mean': quality_issue_rate,
                'has_delay_issue_sum': int(delay_issue_rate * 20),
                'has_delay_issue_mean': delay_issue_rate,
                'has_quantity_issue_sum': int(quantity_issue_rate * 20),
                'has_quantity_issue_mean': quantity_issue_rate,
                'quantity_accuracy': accuracy,
                'total_issues': int(issue_rate * 60),
                'issue_rate': issue_rate,
                'risk_score': risk_score
            }

            # Predict
            X = pd.DataFrame([features])
            prediction = self.model.predict(X)[0]
            probability = self.model.predict_proba(X)[0, 1]
            risk_level = config.get_risk_level(probability)

            # Show result
            self._show_result(prediction, probability, risk_level,
                              quality, delay, accuracy, quality_issues)

            # Save option
            save = input("\n\nSave report? (y/n): ").strip().lower()
            if save == 'y':
                self._save_report(prediction, probability, risk_level, features)

        except Exception as e:
            print(f"\n Error: {e}")
    # Get numeric input
    def _get_number(self, prompt, min_val, max_val):

        while True:
            try:
                value = input(prompt)
                if not value.strip():
                    print("   Please enter a value.")
                    continue
                value = float(value)
                if min_val is not None and value < min_val:
                    print(f"   Value must be at least {min_val}")
                    continue
                if max_val is not None and value > max_val:
                    print(f"   Value must be at most {max_val}")
                    continue
                return value
            except ValueError:
                print("   Please enter a valid number.")


    # Get choice inpu
    def _get_choice(self, prompt, options):

        while True:
            try:
                value = input(prompt)
                if not value.strip():
                    print("   Please enter a choice.")
                    continue
                value = int(value)
                if value in options:
                    return value
                print(f"   Please enter {options}")
            except ValueError:
                print("   Please enter a number.")

    # Display prediction result
    def _show_result(self, prediction, probability, risk_level,
                     quality, delay, accuracy, quality_issues):


        print("\n" + "=" * 60)
        print("   RESULT")
        print("=" * 60)

        # Risk meter
        risk_percent = int(probability * 100)
        bar_length = 40
        filled = int(bar_length * probability)
        bar = "█" * filled + "░" * (bar_length - filled)

        if probability >= 0.6:
            symbol = " HIGH RISK"
        elif probability >= 0.3:
            symbol = " MEDIUM RISK"
        else:
            symbol = " LOW RISK"

        print(f"\n   [{bar}] {risk_percent}%")
        print(f"   {symbol}")

        # Verdict
        print("\n" + "-" * 60)
        if prediction == 1:
            print("     VERDICT: POTENTIAL FRAUD")
            print("   ️  Immediate attention needed")
        else:
            print("    VERDICT: LOW RISK")
            print("    Supplier appears reliable")

        # Metrics
        print(f"\n    SUMMARY:")
        print(f"      Quality:     {quality:.0f}/100")
        print(f"      Delivery:    {delay:.0f} days late")
        print(f"      Accuracy:    {accuracy:.0f}%")
        print(f"      Issues:      {quality_issues:.0f}%")

        # Recommendation
        print("\n    ACTION:")
        if prediction == 1:
            if probability > 0.8:
                print("       TERMINATE - Critical risk")
            else:
                print("       INVESTIGATE - High risk")
            print("      → Audit immediately")
            print("      → Find alternatives")
        elif probability >= 0.3:
            print("       MONITOR - Medium risk")
            print("      → Regular reviews needed")
        else:
            print("       CONTINUE - Low risk")
            print("      → Standard monitoring")


    # Save prediction report
    def _save_report(self, prediction, probability, risk_level, features):

        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"fraud_check_{timestamp}.txt"
            filepath = config.OUTPUTS_DIR / filename

            with open(filepath, 'w') as f:
                f.write("FRAUD RISK REPORT\n")

                f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

                if prediction == 1:
                    f.write("VERDICT: FRAUD DETECTED\n")
                else:
                    f.write("VERDICT: SAFE\n")

                f.write(f"\nRisk Score: {probability:.1%}\n")
                f.write(f"Risk Level: {risk_level}\n\n")

                f.write("Metrics:\n")
                f.write(f"  Quality: {features['quality_score_mean']:.0f}/100\n")
                f.write(f"  Delivery Delay: {features['delivery_delay_days_mean']:.0f} days\n")
                f.write(f"  Accuracy: {features['quantity_accuracy']:.0f}%\n\n")

                f.write("Recommendation:\n")
                if prediction == 1:
                    f.write("  - Immediate investigation required\n")
                    f.write("  - Review all transactions\n")
                else:
                    f.write("  - Continue normal monitoring\n")

                f.write("\n" + "=" * 60 + "\n")

            print(f"\n✓ Saved to: {filepath}")

        except Exception as e:
            print(f"\ Save failed: {e}")


def main():
    print(" FRAUD DETECTION SYSTEM")

    predictor = FraudPredictor()

    try:
        predictor.load_model()
    except Exception as e:
        print(f"\n {e}")
        return

    while True:
        print("   MENU")
        print("-" * 60)
        print("   1. Check a supplier")
        print("   2. Exit")

        choice = input("\n   Choose (1 or 2): ").strip()

        if choice == '1':
            predictor.predict_simple()
        elif choice == '2':
            print("\n   Thank you!")
            break
        else:
            print("   Invalid choice")


if __name__ == "__main__":
    main()