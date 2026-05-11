import os
import argparse
from datetime import datetime
import pandas as pd

from LoadData import DataLoader
from Preprocess import DataPreprocessor
from ModelBase import ModelFactory
from Utilities import ModelUtils, ConfigUtils


#     Train inventory prediction model
def train_model(model_type: str = 'RandomForest',
                data_dir: str = 'datasets',
                model_dir: str = 'models',
                test_size: float = 0.2,
                save_model: bool = True):

    


    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Model type: {model_type}")
    
    #  Load Data
    print("\n[1/5] Loading Data...")
    loader = DataLoader(data_dir=data_dir)
    historical, inventory, supplier = loader.load_all()
    loader.validate_data_consistency()
    
    # Preprocess Data
    print("\n[2/5] Preprocessing Data...")
    preprocessor = DataPreprocessor()
    X_train, X_test, y_train, y_test = preprocessor.prepare_train_data(
        historical,
        target_column='sales',
        test_size=test_size
    )
    
    # Create Model
    print("\n[3/5] Creating Model...")
    model = ModelFactory.create_model(model_type)
    
    # Train Model
    print("\n[4/5] Training Model...")
    model.fit(X_train, y_train)
    
    #  Evaluate Model
    print("\n[5/5] Evaluating Model...")
    
    # Training metrics
    train_pred = model.predict(X_train)
    train_metrics = ModelUtils.calculate_metrics(y_train.values, train_pred)
    ModelUtils.print_metrics(train_metrics, "Training Metrics")
    
    # Test metrics
    test_metrics = model.evaluate(X_test, y_test)
    ModelUtils.print_metrics(test_metrics, "Test Metrics")
    
    # Feature importance
    if hasattr(model.model, 'feature_importances_'):
        print("\nTop 10 Important Features:")
        feature_imp = model.get_feature_importance(preprocessor.feature_columns)
        print(feature_imp.head(10).to_string(index=False))
    
    #  Save Model and Preprocessor
    if save_model:
        print("\n" + "="*80)
        print("SAVING MODEL AND PREPROCESSOR")
        print("="*80)
        
        os.makedirs(model_dir, exist_ok=True)
        
        # Save model
        model_path = os.path.join(model_dir, f'{model_type.lower()}_model.pkl')
        ModelUtils.save_model(model, model_path)
        
        # Save preprocessor
        preprocessor_path = os.path.join(model_dir, 'preprocessor.pkl')
        ModelUtils.save_model(preprocessor, preprocessor_path)
        
        # Save training metadata
        metadata = {
            'model_type': model_type,
            'training_date': datetime.now().isoformat(),
            'training_samples': len(X_train),
            'test_samples': len(X_test),
            'features': preprocessor.feature_columns,
            'train_metrics': train_metrics,
            'test_metrics': test_metrics,
            'model_params': model.params if hasattr(model, 'params') else {}
        }
        
        metadata_path = os.path.join(model_dir, 'training_metadata.pkl')
        ModelUtils.save_model(metadata, metadata_path)
        
        print(f"✓ All files saved to: {model_dir}/")
    

    print("\n" + "="*80)
    print("TRAINING SUMMARY")
    print("="*80)
    print(f"Model Type: {model_type}")
    print(f"Training Samples: {len(X_train)}")
    print(f"Test Samples: {len(X_test)}")
    print(f"Number of Features: {len(preprocessor.feature_columns)}")
    print(f"\nPerformance:")
    print(f"  Training R²: {train_metrics['R2']:.4f}")
    print(f"  Test R²: {test_metrics['R2']:.4f}")
    print(f"  Test RMSE: {test_metrics['RMSE']:.2f}")
    print(f"  Test MAE: {test_metrics['MAE']:.2f}")
    
    if test_metrics['R2'] > 0.80:
        print(f"\n Excellent model performance (R² > 0.80)")
    elif test_metrics['R2'] > 0.60:
        print(f"\n Good model performance (R² > 0.60)")
    else:
        print(f"\n Model may need improvement (R² < 0.60)")
    
    print("="*80)
    print(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    return model, preprocessor, test_metrics


def main():

    parser = argparse.ArgumentParser(description='Train Inventory Prediction Model')
    
    parser.add_argument('--model', type=str, default='RandomForest',
                       choices=['RandomForest', 'GradientBoosting', 'Linear'],
                       help='Type of model to train')
    
    parser.add_argument('--data-dir', type=str, default='datasets',
                       help='Directory containing datasets')
    
    parser.add_argument('--model-dir', type=str, default='models',
                       help='Directory to save trained model')
    
    parser.add_argument('--test-size', type=float, default=0.2,
                       help='Proportion of data for testing (0.0-1.0)')
    
    parser.add_argument('--no-save', action='store_true',
                       help='Do not save the trained model')
    
    args = parser.parse_args()
    
    # Train model
    train_model(
        model_type=args.model,
        data_dir=args.data_dir,
        model_dir=args.model_dir,
        test_size=args.test_size,
        save_model=not args.no_save
    )


if __name__ == "__main__":
    main()
