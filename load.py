import pandas as pd
import numpy as np
from typing import Tuple, Optional, Dict
import warnings

warnings.filterwarnings('ignore')

# Handle data loading and initial preprocessing
class DataLoader:


    def __init__(self, data_path: str):
        self.data_path = data_path
        self.df = None

    # "Load the dataset from CSV
    def load_data(self) -> pd.DataFrame:

        print(f"Loading data from {self.data_path}...")
        self.df = pd.read_csv(self.data_path)
        print(f"Dataset shape: {self.df.shape}")
        print(f"Columns: {list(self.df.columns)}")
        return self.df

    def get_data_summary(self) -> Dict:

        if self.df is None:
            return {}

        return {
            'shape': self.df.shape,
            'columns': list(self.df.columns),
            'missing_values': self.df.isnull().sum().to_dict(),
            'data_types': self.df.dtypes.astype(str).to_dict(),
            'numeric_summary': self.df.describe().to_dict() if len(
                self.df.select_dtypes(include=[np.number]).columns) > 0 else {}
        }


   # Validate data integrity
    def validate_data(self) -> Tuple[bool, list]:

        if self.df is None:
            return False, ["No data loaded"]

        issues = []

        # Check for required columns
        required_cols = ['transport_mode', 'distance_km', 'total_cost_usd', 'duration_hours']
        missing_cols = [col for col in required_cols if col not in self.df.columns]
        if missing_cols:
            issues.append(f"Missing required columns: {missing_cols}")

        # Check for empty dataset
        if len(self.df) == 0:
            issues.append("Dataset is empty")

        # Check for excessive missing values
        missing_percentages = (self.df.isnull().sum() / len(self.df)) * 100
        high_missing = missing_percentages[missing_percentages > 50].to_dict()
        if high_missing:
            issues.append(f"Columns with >50% missing values: {high_missing}")

        return len(issues) == 0, issues

    def sample_data(self, n: int = 5) -> pd.DataFrame:

        if self.df is not None:
            return self.df.head(n)
        return pd.DataFrame()