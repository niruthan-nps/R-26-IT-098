import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report
import json

import config
from data_loader import DataLoader
from models import get_model


# Handle model training workflow
class ModelTrainer:


    def __init__(self, model_type='random_forest'):
        self.model_type = model_type
        self.model = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.metrics = {}


   # Load and prepare data"
    def load_data(self):

        print("Loading and preparing data...")
        loader = DataLoader()

        if config.PROCESSED_DATA_PATH.exists():
            print("Loading existing processed data...")
            loader.load_processed_data()
        else:
            print("Processing raw data...")
            loader.load_raw_data()
            loader.validate_data()
            loader.engineer_features()
            loader.aggregate_supplier_features()
            loader.save_processed_data()

        X, y = loader.prepare_features_target()
        return X, y
    # Split data into train and test sets
    def split_data(self, X, y):

        print(f"Splitting data (test_size={config.TEST_SIZE})...")

        stratify = y if config.STRATIFY else None

        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=config.TEST_SIZE,
            random_state=config.RANDOM_STATE, stratify=stratify
        )

        print(f"✓ Train: {len(self.X_train)} samples (fraud: {self.y_train.mean():.2%})")
        print(f"✓ Test: {len(self.X_test)} samples (fraud: {self.y_test.mean():.2%})")

        return self.X_train, self.X_test, self.y_train, self.y_test


    # Train the mode
    def train_model(self):

        print("TRAINING MODEL")
        self.model = get_model(self.model_type)
        self.model.fit(self.X_train, self.y_train)

        print(" Model training complete")
        return self.model
    # Evaluate model performance
    def evaluate_model(self):


        print("MODEL EVALUATION")

        # Train performance
        print("\n TRAIN SET:")
        train_metrics = self.model.evaluate(self.X_train, self.y_train)
        self._print_metrics(train_metrics)

        # Test performance
        print("\n TEST SET:")
        test_metrics = self.model.evaluate(self.X_test, self.y_test)
        self._print_metrics(test_metrics)

        # Detailed report
        print("\n DETAILED REPORT (Test Set):")
        self._print_classification_report()

        self.metrics = {'train': train_metrics, 'test': test_metrics}

        # Cross-validation
        print("\n CROSS-VALIDATION:")
        self._cross_validate()

        return self.metrics

    def _print_metrics(self, metrics):
        """Print metrics nicely"""
        print(f"  Accuracy:  {metrics['accuracy']:.4f} ({metrics['accuracy'] * 100:.2f}%)")
        print(f"  Precision: {metrics['precision']:.4f} ({metrics['precision'] * 100:.2f}%)")
        print(f"  Recall:    {metrics['recall']:.4f} ({metrics['recall'] * 100:.2f}%)")
        print(f"  F1 Score:  {metrics['f1_score']:.4f} ({metrics['f1_score'] * 100:.2f}%)")

        if 'roc_auc' in metrics:
            print(f"  ROC-AUC:   {metrics['roc_auc']:.4f} ({metrics['roc_auc'] * 100:.2f}%)")

        if 'confusion_matrix' in metrics:
            cm = metrics['confusion_matrix']

    # Print detailed classification report
    def _print_classification_report(self):
        y_pred = self.model.predict(self.X_test)
        report = classification_report(self.y_test, y_pred,
                                       target_names=['Safe', 'Fraud'])
        print(report)

    # Perform cross-validation
    def _cross_validate(self):

        try:
            X_combined = pd.concat([self.X_train, self.X_test])
            y_combined = pd.concat([self.y_train, self.y_test])
            X_scaled = self.model.scaler.transform(X_combined)

            cv_scores = cross_val_score(
                self.model.model, X_scaled, y_combined,
                cv=config.CV_FOLDS, scoring=config.CV_SCORING
            )

            print(f"  Scores: {cv_scores}")
            print(f"  Mean: {cv_scores.mean():.4f} (±{cv_scores.std():.4f})")

            self.metrics['cv_mean'] = float(cv_scores.mean())
            self.metrics['cv_std'] = float(cv_scores.std())

        except Exception as e:
            print(f"  Warning: {e}")

    # save trained model
    def save_model(self):

        filepath = config.BEST_MODEL_PATH
        print(f"\ Saving model to {filepath}...")
        self.model.save_model(filepath)
        return filepath


    # Save metrics to file
    def save_metrics(self):
        filepath = config.METRICS_PATH
        print(f" Saving metrics to {filepath}...")

        def convert(obj):
            if isinstance(obj, dict):
                return {k: convert(v) for k, v in obj.items()}
            elif isinstance(obj, (np.integer, np.floating)):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            return obj

        with open(filepath, 'w') as f:
            json.dump(convert(self.metrics), f, indent=2)

        print("✓ Metrics saved")

    def print_summary(self):
        """Print training summary"""
        print("\n" + "=" * 60)
        print("TRAINING SUMMARY")
        print("=" * 60)

        print(f"\n Model: {self.model_type.upper()}")
        print(f" Training samples: {len(self.X_train)}")
        print(f" Test samples: {len(self.X_test)}")

        print(f"\n Performance:")
        print(f"  Test Accuracy: {self.metrics['test']['accuracy'] * 100:.2f}%")
        print(f"  Test Precision: {self.metrics['test']['precision'] * 100:.2f}%")
        print(f"  Test Recall: {self.metrics['test']['recall'] * 100:.2f}%")
        print(f"  Test F1 Score: {self.metrics['test']['f1_score'] * 100:.2f}%")

        if 'roc_auc' in self.metrics['test']:
            print(f"  Test ROC-AUC: {self.metrics['test']['roc_auc'] * 100:.2f}%")

        # Assessment
        acc = self.metrics['test']['accuracy']
        if acc >= 0.9:
            print(f"\n Excellent model!")
        elif acc >= 0.8:
            print(f"\n Good model!")
        elif acc >= 0.7:
            print(f"\n Fair model")
        else:
            print(f"\n Needs improvement")

    def run_pipeline(self):

        print("SUPPLIER FRAUD DETECTION - TRAINING")
        X, y = self.load_data()
        self.split_data(X, y)
        self.train_model()
        self.evaluate_model()
        self.save_model()
        self.save_metrics()
        self.print_summary()

        print("\n" + "=" * 60)
        print("✓ TRAINING COMPLETE")
        print("=" * 60)

        return self.model, self.metrics
def main():
    trainer = ModelTrainer(model_type='random_forest')
    model, metrics = trainer.run_pipeline()
    print("\nNow run: python predict.py")


if __name__ == "__main__":
    main()