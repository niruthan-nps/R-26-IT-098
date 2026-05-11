import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from typing import Tuple, List, Optional
import warnings
warnings.filterwarnings('ignore')

from Utilities import DateUtils, DataUtils


# Preprocess data for model training and prediction
class DataPreprocessor:

    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = None
        self.fitted = False

    # Create all features for modeling
    def create_features(self, 
                       df: pd.DataFrame,
                       include_lags: bool = True,
                       include_rolling: bool = True,
                       lag_periods: List[int] = [1, 7, 14, 30],
                       rolling_windows: List[int] = [7, 14, 30]) -> pd.DataFrame:

        print("Creating features...")
        df = df.copy()
        
        # Ensure date is datetime
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values(['product_id', 'date']).reset_index(drop=True)
        
        # Date features
        if 'date' in df.columns:
            df = DateUtils.extract_date_features(df, 'date')
            print(f"  ✓ Added date features")
        
        # Lag features
        if include_lags and 'sales' in df.columns:
            df = DateUtils.create_lag_features(df, 'sales', lag_periods, 'product_id')
            print(f"   Added lag features: {lag_periods}")
        
        # Rolling statistics
        if include_rolling and 'sales' in df.columns:
            df = DateUtils.create_rolling_features(df, 'sales', rolling_windows, 'product_id')
            print(f"  Added rolling features: {rolling_windows}")
        
        # 4. Interaction features
        if 'price' in df.columns and 'promotion' in df.columns:
            df['price_with_promo'] = df['price'] * (1 - df['promotion'] * 0.2)
            print(f"   Added interaction features")
        
        # 5. Product-level statistics (if multiple products)
        if len(df['product_id'].unique()) > 1:
            product_stats = DataUtils.get_product_statistics(df, 'product_id', 'sales')
            df = df.merge(product_stats[['product_id', 'avg_sales', 'cv']], 
                         on='product_id', how='left', suffixes=('', '_product_avg'))
            print(f"  ✓ Added product statistics")
        
        return df

    #  Encode categorical variables
    def encode_categorical(self, 
                          df: pd.DataFrame,
                          categorical_columns: List[str],
                          fit: bool = True) -> pd.DataFrame:

        df = df.copy()
        
        for col in categorical_columns:
            if col not in df.columns:
                continue
                
            if fit:
                # Fit and transform
                self.label_encoders[col] = LabelEncoder()
                df[col] = self.label_encoders[col].fit_transform(df[col].astype(str))
            else:
                # Transform only
                if col in self.label_encoders:
                    # Handle unseen categories
                    df[col] = df[col].astype(str).apply(
                        lambda x: x if x in self.label_encoders[col].classes_ 
                        else self.label_encoders[col].classes_[0]
                    )
                    df[col] = self.label_encoders[col].transform(df[col])
        
        return df

    #  Select features for modeling
    def select_features(self, df: pd.DataFrame) -> List[str]:

        # Exclude non-feature columns
        exclude_cols = ['date', 'sales', 'product_name', 'stock_level']
        
        # Select numeric columns
        feature_cols = [col for col in df.columns 
                       if col not in exclude_cols 
                       and df[col].dtype in ['int64', 'float64', 'int32', 'float32']]
        
        return feature_cols


    #  Prepare data for training
    def prepare_train_data(self, 
                          df: pd.DataFrame,
                          target_column: str = 'sales',
                          test_size: float = 0.2) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:

        print("\nPreparing training data...")
        
        # Create features
        df = self.create_features(df)
        
        # Encode categorical
        categorical_cols = ['product_id', 'category'] if 'category' in df.columns else ['product_id']
        df = self.encode_categorical(df, categorical_cols, fit=True)
        
        # Select features
        self.feature_columns = self.select_features(df)
        print(f"  Selected {len(self.feature_columns)} features")
        
        # Remove rows with missing values
        required_cols = self.feature_columns + [target_column]
        df_clean = df[required_cols].dropna()
        
        removed = len(df) - len(df_clean)
        if removed > 0:
            print(f"  Removed {removed} rows with missing values")
        
        # Split features and target
        X = df_clean[self.feature_columns]
        y = df_clean[target_column]
        
        # Train-test split (time-based)
        split_idx = int(len(X) * (1 - test_size))
        X_train = X.iloc[:split_idx]
        X_test = X.iloc[split_idx:]
        y_train = y.iloc[:split_idx]
        y_test = y.iloc[split_idx:]
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Convert back to DataFrame to preserve column names
        X_train = pd.DataFrame(X_train_scaled, columns=self.feature_columns, index=X_train.index)
        X_test = pd.DataFrame(X_test_scaled, columns=self.feature_columns, index=X_test.index)
        
        self.fitted = True
        
        print(f"  Training set: {len(X_train)} samples")
        print(f"  Test set: {len(X_test)} samples")
        print(f"  Features: {self.feature_columns[:10]}... ({len(self.feature_columns)} total)")
        
        return X_train, X_test, y_train, y_test


    #   Prepare data for prediction
    def prepare_prediction_data(self, 
                               df: pd.DataFrame,
                               historical_df: Optional[pd.DataFrame] = None) -> pd.DataFrame:

        if not self.fitted:
            raise ValueError("Preprocessor not fitted. Call prepare_train_data first.")
        
        print("\nPreparing prediction data...")

        if historical_df is not None:
            df = self._merge_with_history(df, historical_df)

        df = self.create_features(df, include_lags=False, include_rolling=False)
        categorical_cols = ['product_id', 'category'] if 'category' in df.columns else ['product_id']
        df = self.encode_categorical(df, categorical_cols, fit=False)
        

        available_features = [col for col in self.feature_columns if col in df.columns]
        

        for col in self.feature_columns:
            if col not in df.columns:
                df[col] = 0
        
        X = df[self.feature_columns]
        

        X_scaled = self.scaler.transform(X)
        X = pd.DataFrame(X_scaled, columns=self.feature_columns, index=X.index)
        
        print(f"  Prepared {len(X)} samples for prediction")
        
        return X


    #  Merge current inventory with historical sales data
    def _merge_with_history(self, 
                           current_df: pd.DataFrame,
                           historical_df: pd.DataFrame) -> pd.DataFrame:

        # Get recent statistics from history
        recent_history = historical_df.groupby('product_id').tail(30)
        
        stats = recent_history.groupby('product_id').agg({
            'sales': ['mean', 'std', 'max', 'min']
        }).reset_index()
        
        stats.columns = ['product_id', 'avg_sales', 'std_sales', 'max_sales', 'min_sales']
        
        # Merge with current inventory
        merged = current_df.merge(stats, on='product_id', how='left')
        
        # Fill missing values
        merged = merged.fillna(0)
        
        return merged
    
    def get_feature_importance_names(self) -> List[str]:
        return self.feature_columns if self.feature_columns else []


