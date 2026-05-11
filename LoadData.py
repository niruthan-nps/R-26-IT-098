import pandas as pd
import os
from typing import Tuple, Optional

class DataLoader:

# Directory containing dataset files
    def __init__(self, data_dir: str = 'datasets'):
        self.data_dir = data_dir
        self.historical_sales = None
        self.current_inventory = None
        self.supplier_data = None

    #  Load historical sales data
    def load_historical_sales(self, filename: str = 'historical_sales.csv') -> pd.DataFrame:

        filepath = os.path.join(self.data_dir, filename)
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Historical sales file not found: {filepath}")
        
        print(f"Loading historical sales from: {filepath}")
        df = pd.read_csv(filepath)
        
        # Validate required columns
        required_cols = ['date', 'product_id', 'sales']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        
        # Convert date to datetime
        df['date'] = pd.to_datetime(df['date'])
        
        print(f" Loaded {len(df)} sales records")
        print(f"  Date range: {df['date'].min()} to {df['date'].max()}")
        print(f"  Products: {df['product_id'].nunique()}")
        print(f"  Columns: {list(df.columns)}")
        
        self.historical_sales = df
        return df
    # Load current inventory data
    def load_current_inventory(self, filename: str = 'current_inventory.csv') -> pd.DataFrame:

        filepath = os.path.join(self.data_dir, filename)
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Current inventory file not found: {filepath}")
        
        print(f"\nLoading current inventory from: {filepath}")
        df = pd.read_csv(filepath)
        
        # Validate required columns
        required_cols = ['product_id', 'current_stock']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        
        print(f" Loaded {len(df)} inventory records")
        print(f"  Products: {df['product_id'].nunique()}")
        print(f"  Total stock: {df['current_stock'].sum():.0f} units")
        print(f"  Columns: {list(df.columns)}")
        
        self.current_inventory = df
        return df

    # Load supplier data
    def load_supplier_data(self, filename: str = 'supplier_data.csv') -> Optional[pd.DataFrame]:

        filepath = os.path.join(self.data_dir, filename)
        
        if not os.path.exists(filepath):
            print(f"\n⚠ Supplier data file not found: {filepath} (optional)")
            self.supplier_data = None
            return None
        
        print(f"\nLoading supplier data from: {filepath}")
        df = pd.read_csv(filepath)
        
        print(f"✓ Loaded {len(df)} supplier records")
        print(f"  Unique suppliers: {df['supplier_name'].nunique()}")
        print(f"  Products covered: {df['product_id'].nunique()}")
        
        self.supplier_data = df
        return df

    # Load all datasets
    def load_all(self) -> Tuple[pd.DataFrame, pd.DataFrame, Optional[pd.DataFrame]]:

        print("LOADING ALL DATASETS")

        historical = self.load_historical_sales()
        inventory = self.load_current_inventory()
        supplier = self.load_supplier_data()
        

        print("DATA LOADING COMPLETE")

        return historical, inventory, supplier

    # Validate consistency between datasets
    def validate_data_consistency(self) -> bool:

        if self.historical_sales is None or self.current_inventory is None:
            print(" Not all required datasets are loaded")
            return False

        print("VALIDATING DATA CONSISTENCY")

        
        # Check if all products in inventory have historical data
        hist_products = set(self.historical_sales['product_id'].unique())
        inv_products = set(self.current_inventory['product_id'].unique())
        
        missing_history = inv_products - hist_products
        if missing_history:
            print(f" Warning: {len(missing_history)} products in inventory lack historical data")
            print(f"  Products: {list(missing_history)[:5]}...")
        
        missing_inventory = hist_products - inv_products
        if missing_inventory:
            print(f" Warning: {len(missing_inventory)} products have history but no current inventory")
            print(f"  Products: {list(missing_inventory)[:5]}...")
        
        common_products = hist_products & inv_products
        print(f" {len(common_products)} products have both history and inventory data")
        
        # Check for missing values
        print("\nMissing value check:")
        print(f"  Historical sales: {self.historical_sales.isnull().sum().sum()} missing values")
        print(f"  Current inventory: {self.current_inventory.isnull().sum().sum()} missing values")
        
        # Check date range
        date_range = (self.historical_sales['date'].max() - 
                     self.historical_sales['date'].min()).days
        print(f"\nHistorical data coverage: {date_range} days")
        
        if date_range < 180:
            print(f"Warning: Less than 6 months of data (recommended minimum)")

        
        return len(common_products) > 0

    # Get summary statistics of loaded data
    def get_summary_statistics(self) -> dict:
        if self.historical_sales is None:
            return {}
        
        stats = {
            'total_sales_records': len(self.historical_sales),
            'total_products': self.historical_sales['product_id'].nunique(),
            'date_range_days': (self.historical_sales['date'].max() - 
                               self.historical_sales['date'].min()).days,
            'avg_daily_sales': self.historical_sales.groupby('date')['sales'].sum().mean(),
            'total_units_sold': self.historical_sales['sales'].sum(),
        }
        
        if self.current_inventory is not None:
            stats['total_inventory_products'] = len(self.current_inventory)
            stats['total_stock_units'] = self.current_inventory['current_stock'].sum()
        
        if self.supplier_data is not None:
            stats['total_suppliers'] = self.supplier_data['supplier_name'].nunique()
            stats['total_supplier_relationships'] = len(self.supplier_data)
        
        return stats

def main():
    loader = DataLoader()
    historical, inventory, supplier = loader.load_all()
    loader.validate_data_consistency()
    

