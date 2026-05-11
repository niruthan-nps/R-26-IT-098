import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any
import pickle
import os

# Date-related utility functions"
class DateUtils:

    @staticmethod
    #  Extract time-based features from date column
    def extract_date_features(df: pd.DataFrame, date_column: str = 'date') -> pd.DataFrame:

        df = df.copy()
        df[date_column] = pd.to_datetime(df[date_column])
        
        df['year'] = df[date_column].dt.year
        df['month'] = df[date_column].dt.month
        df['day'] = df[date_column].dt.day
        df['day_of_week'] = df[date_column].dt.dayofweek
        df['day_of_year'] = df[date_column].dt.dayofyear
        df['week_of_year'] = df[date_column].dt.isocalendar().week
        df['quarter'] = df[date_column].dt.quarter
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        df['is_month_start'] = df[date_column].dt.is_month_start.astype(int)
        df['is_month_end'] = df[date_column].dt.is_month_end.astype(int)
        
        return df
    
    @staticmethod
    #   Create lag features for time series
    def create_lag_features(df: pd.DataFrame, 
                          column: str, 
                          lags: List[int],
                          group_by: str = 'product_id') -> pd.DataFrame:

        df = df.copy()
        
        for lag in lags:
            df[f'{column}_lag_{lag}'] = df.groupby(group_by)[column].shift(lag)
        
        return df
    
    @staticmethod
    # Create rolling window features
    def create_rolling_features(df: pd.DataFrame,
                              column: str,
                              windows: List[int],
                              group_by: str = 'product_id') -> pd.DataFrame:

        df = df.copy()
        
        for window in windows:
            df[f'{column}_rolling_mean_{window}'] = df.groupby(group_by)[column].transform(
                lambda x: x.rolling(window=window, min_periods=1).mean()
            )
            df[f'{column}_rolling_std_{window}'] = df.groupby(group_by)[column].transform(
                lambda x: x.rolling(window=window, min_periods=1).std()
            )
            df[f'{column}_rolling_max_{window}'] = df.groupby(group_by)[column].transform(
                lambda x: x.rolling(window=window, min_periods=1).max()
            )
            df[f'{column}_rolling_min_{window}'] = df.groupby(group_by)[column].transform(
                lambda x: x.rolling(window=window, min_periods=1).min()
            )
        
        return df


class ModelUtils:
    @staticmethod
    #         Save model
    def save_model(model: Any, filepath: str) -> None:

        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'wb') as f:
            pickle.dump(model, f)
        print(f" Model saved to: {filepath}")

    @staticmethod
    # Load model
    def load_model(filepath: str) -> Any:

        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")

        with open(filepath, 'rb') as f:
            model = pickle.load(f)
        print(f" Model loaded from: {filepath}")
        return model
    @staticmethod
    #  Calculate regression metrics
    def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
        
        mae = mean_absolute_error(y_true, y_pred)
        mse = mean_squared_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_true, y_pred)
        

        mape = np.mean(np.abs((y_true - y_pred) / (y_true + 1e-10))) * 100
        
        return {
            'MAE': mae,
            'MSE': mse,
            'RMSE': rmse,
            'R2': r2,
            'MAPE': mape
        }
    
    @staticmethod
    def print_metrics(metrics: Dict[str, float], title: str = "Model Metrics") -> None:
        print(f"{title}")
        for metric, value in metrics.items():
            print(f"  {metric:10s}: {value:10.4f}")


# Data manipulation utilities"
class DataUtils:

    
    @staticmethod
    def fill_missing_dates(df: pd.DataFrame, 
                          date_column: str = 'date',
                          group_column: str = 'product_id',
                          fill_value: int = 0) -> pd.DataFrame:

        df = df.copy()
        df[date_column] = pd.to_datetime(df[date_column])
        
        # Create full date range
        min_date = df[date_column].min()
        max_date = df[date_column].max()
        date_range = pd.date_range(start=min_date, end=max_date, freq='D')
        
        # Fill missing dates for each group
        filled_dfs = []
        for group in df[group_column].unique():
            group_df = df[df[group_column] == group].set_index(date_column)
            group_df = group_df.reindex(date_range, fill_value=fill_value)
            group_df[group_column] = group
            filled_dfs.append(group_df.reset_index().rename(columns={'index': date_column}))
        
        return pd.concat(filled_dfs, ignore_index=True)
    
    @staticmethod
    # Remove outliers from data
    def remove_outliers(df: pd.DataFrame, 
                       column: str,
                       method: str = 'iqr',
                       threshold: float = 3.0) -> pd.DataFrame:

        df = df.copy()
        
        if method == 'iqr':
            Q1 = df[column].quantile(0.25)
            Q3 = df[column].quantile(0.75)
            IQR = Q3 - Q1
            lower = Q1 - threshold * IQR
            upper = Q3 + threshold * IQR
            mask = (df[column] >= lower) & (df[column] <= upper)
        
        elif method == 'zscore':
            z_scores = np.abs((df[column] - df[column].mean()) / df[column].std())
            mask = z_scores < threshold
        
        else:
            raise ValueError(f"Unknown method: {method}")
        
        removed = len(df) - mask.sum()
        if removed > 0:
            print(f"⚠ Removed {removed} outliers from '{column}' using {method} method")
        
        return df[mask]
    
    @staticmethod
    # Calculate statistics per product
    def get_product_statistics(df: pd.DataFrame, 
                              product_col: str = 'product_id',
                              sales_col: str = 'sales') -> pd.DataFrame:

        stats = df.groupby(product_col)[sales_col].agg([
            'count', 'sum', 'mean', 'std', 'min', 'max'
        ]).reset_index()
        
        stats.columns = [product_col, 'num_days', 'total_sales', 'avg_sales', 
                        'std_sales', 'min_sales', 'max_sales']
        
        # Coefficient of variation
        stats['cv'] = stats['std_sales'] / (stats['avg_sales'] + 1e-10)
        
        return stats


class DisplayUtils:
    
    @staticmethod
    def print_dataframe_info(df: pd.DataFrame, name: str = "DataFrame") -> None:
        print(f"\n{'='*70}")
        print(f"{name} Information")
        print(f"{'='*70}")
        print(f"Shape: {df.shape[0]} rows × {df.shape[1]} columns")
        print(f"\nColumns: {list(df.columns)}")
        print(f"\nData Types:")
        print(df.dtypes)
        print(f"\nMissing Values:")
        missing = df.isnull().sum()
        if missing.sum() > 0:
            print(missing[missing > 0])
        else:
            print("  No missing values")
        print(f"\nFirst 5 rows:")
        print(df.head())
        print(f"{'='*70}")
    
    @staticmethod
    def print_progress_bar(iteration: int, 
                          total: int, 
                          prefix: str = '', 
                          length: int = 50) -> None:

        percent = 100 * (iteration / float(total))
        filled = int(length * iteration // total)
        bar = '█' * filled + '-' * (length - filled)
        print(f'\r{prefix} |{bar}| {percent:.1f}% Complete', end='')
        if iteration == total:
            print()


class ConfigUtils:
    
    @staticmethod
    def get_default_config() -> Dict[str, Any]:
        return {
            'model': {
                'type': 'RandomForest',
                'n_estimators': 100,
                'max_depth': 15,
                'min_samples_split': 5,
                'random_state': 42
            },
            'features': {
                'lag_periods': [1, 7, 14, 30],
                'rolling_windows': [7, 14, 30],
                'date_features': True
            },
            'prediction': {
                'forecast_days': 30,
                'safety_stock_multiplier': 1.5
            },
            'paths': {
                'data_dir': 'datasets',
                'model_dir': 'models',
                'output_dir': 'outputs'
            }
        }
    
    @staticmethod
    def save_config(config: Dict[str, Any], filepath: str) -> None:
        import json
        with open(filepath, 'w') as f:
            json.dump(config, f, indent=4)
        print(f" Configuration saved to: {filepath}")
    
    @staticmethod
    def load_config(filepath: str) -> Dict[str, Any]:
        import json
        with open(filepath, 'r') as f:
            config = json.load(f)
        return config


