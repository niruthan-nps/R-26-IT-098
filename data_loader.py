
import pandas as pd
import numpy as np
import pickle
from pathlib import Path

import config

# Handle all data loading and preprocessing operations
class DataLoader:


    def __init__(self, dataset_path=None):
        self.dataset_path = dataset_path or config.DATASET_PATH
        self.raw_data = None
        self.processed_data = None
        self.feature_columns = None
        self.target_column = config.TARGET_COLUMN

    # Load raw transaction data from CSV
    def load_raw_data(self):

        print(f"Loading raw data from {self.dataset_path}")

        try:
            self.raw_data = pd.read_csv(self.dataset_path)
            print(f"✓ Loaded {len(self.raw_data)} transactions")
            print(f"✓ Shape: {self.raw_data.shape}")

            if 'transaction_date' in self.raw_data.columns:
                self.raw_data['transaction_date'] = pd.to_datetime(
                    self.raw_data['transaction_date']
                )

            return self.raw_data

        except Exception as e:
            print(f"Error loading data: {e}")
            raise

    # Validate data quality
    def validate_data(self):

        print("Validating data quality...")

        if self.raw_data is None:
            raise ValueError("No data loaded. Call load_raw_data() first.")

        missing_counts = self.raw_data.isnull().sum()
        if missing_counts.any():
            print(f" Missing values found:\n{missing_counts[missing_counts > 0]}")

        required_columns = [
            'supplier_id', 'quality_score', 'delivery_delay_days',
            'ordered_quantity', 'delivered_quantity'
        ]

        missing_columns = set(required_columns) - set(self.raw_data.columns)
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")

        print("✓ Data validation complete")
        return True

    # Create derived features
    def engineer_features(self):

        print("Engineering features...")

        df = self.raw_data.copy()

        df['quantity_accuracy'] = (
                df['delivered_quantity'] / df['ordered_quantity'] * 100
        ).clip(0, 150)

        df['quantity_discrepancy'] = (
                (df['ordered_quantity'] - df['delivered_quantity']) /
                df['ordered_quantity']
        ).clip(-0.5, 1.0)

        if 'has_quality_issue' not in df.columns:
            df['has_quality_issue'] = (
                    df['quality_score'] < config.QUALITY_THRESHOLD
            ).astype(int)

        if 'has_delay_issue' not in df.columns:
            df['has_delay_issue'] = (
                    df['delivery_delay_days'] > config.DELAY_THRESHOLD
            ).astype(int)

        if 'has_quantity_issue' not in df.columns:
            df['has_quantity_issue'] = (
                    df['quantity_discrepancy'] > config.QUANTITY_DISCREPANCY_THRESHOLD
            ).astype(int)

        df['effective_unit_price'] = df['unit_price'] * (
                df['ordered_quantity'] / df['delivered_quantity'].replace(0, 1)
        )

        print(f" Feature engineering complete")
        self.raw_data = df
        return df


    # Aggregate to supplier-level features
    def aggregate_supplier_features(self):

        print("Aggregating features by supplier...")

        if self.raw_data is None:
            raise ValueError("No data to aggregate")

        agg_dict = config.AGGREGATION_CONFIG
        supplier_features = self.raw_data.groupby('supplier_id').agg(agg_dict)

        supplier_features.columns = [
            '_'.join(col).strip('_') for col in supplier_features.columns.values
        ]
        supplier_features.reset_index(inplace=True)

        supplier_features['quantity_accuracy'] = (
                supplier_features['delivered_quantity_sum'] /
                supplier_features['ordered_quantity_sum'] * 100
        )

        supplier_features['total_issues'] = (
                supplier_features['has_quality_issue_sum'] +
                supplier_features['has_delay_issue_sum'] +
                supplier_features['has_quantity_issue_sum']
        )

        supplier_features['issue_rate'] = (
                                                  supplier_features['has_quality_issue_mean'] +
                                                  supplier_features['has_delay_issue_mean'] +
                                                  supplier_features['has_quantity_issue_mean']
                                          ) / 3

        supplier_features['risk_score'] = supplier_features.apply(
            lambda row: config.calculate_risk_score(
                row['quality_score_mean'],
                row['delivery_delay_days_mean'],
                row['quantity_accuracy'],
                row['issue_rate']
            ),
            axis=1
        )

        transaction_counts = self.raw_data.groupby('supplier_id').size()
        supplier_features['transaction_count'] = transaction_counts.values

        print(f" Aggregated to {len(supplier_features)} suppliers")

        self.processed_data = supplier_features
        return supplier_features

 # Prepare feature matrix X and target vector y
    def prepare_features_target(self):

        print("Preparing features and target...")

        if self.processed_data is None:
            raise ValueError("No processed data. Run aggregation first.")

        available_features = [
            col for col in config.FEATURE_COLUMNS
            if col in self.processed_data.columns
        ]

        self.feature_columns = available_features

        X = self.processed_data[self.feature_columns]
        y = self.processed_data[self.target_column]

        if X.isnull().any().any():
            print(" Missing values detected. Filling with median.")
            X = X.fillna(X.median())

        print(f"✓ Features: {X.shape[1]}, Samples: {X.shape[0]}")
        print(f"✓ Fraud cases: {y.sum()} ({y.mean():.2%})")

        return X, y

    # Save processed data
    def save_processed_data(self, filepath=None):

        filepath = filepath or config.PROCESSED_DATA_PATH

        print(f"Saving processed data to {filepath}")

        data_package = {
            'processed_data': self.processed_data,
            'feature_columns': self.feature_columns,
            'target_column': self.target_column,
            'raw_data': self.raw_data
        }

        with open(filepath, 'wb') as f:
            pickle.dump(data_package, f)

        print("✓ Data saved successfully")

    # Load previously processed data
    def load_processed_data(self, filepath=None):

        filepath = filepath or config.PROCESSED_DATA_PATH

        print(f"Loading processed data from {filepath}")

        with open(filepath, 'rb') as f:
            data_package = pickle.load(f)

        self.processed_data = data_package['processed_data']
        self.feature_columns = data_package['feature_columns']
        self.target_column = data_package['target_column']
        self.raw_data = data_package.get('raw_data')

        print("✓ Data loaded successfully")
        return self.processed_data