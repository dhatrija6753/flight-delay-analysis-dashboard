# utils/data_loader.py
import pandas as pd
import numpy as np
from pathlib import Path
import config


class DataLoader:
    def __init__(self):
        self.df = None
        self.categorical_cols = None
        self.numerical_cols = None

    def load_data(self, filepath=None):
        """Load the dataset from CSV"""
        if filepath is None:
            filepath = config.DATA_FILE

        print(f"Loading data from: {filepath}")
        self.df = pd.read_csv(filepath, nrows=10000)  # Loading sample for speed

        # Identify column types
        self._identify_column_types()
        return self.df

    def _identify_column_types(self):
        """Identify categorical and numerical columns"""
        if self.df is None:
            return

        # Simple heuristic for categorical vs numerical
        self.categorical_cols = []
        self.numerical_cols = []

        for col in self.df.columns:
            if self.df[col].dtype == 'object':
                self.categorical_cols.append(col)
            elif pd.api.types.is_numeric_dtype(self.df[col]):
                self.numerical_cols.append(col)
            else:
                # For mixed types, check unique values
                unique_ratio = self.df[col].nunique() / len(self.df)
                if unique_ratio < 0.1:  # Less than 10% unique values
                    self.categorical_cols.append(col)
                else:
                    self.numerical_cols.append(col)

    def get_categorical_head(self, n=5):
        """Get head of categorical columns only"""
        if self.df is None or self.categorical_cols is None:
            return pd.DataFrame()
        return self.df[self.categorical_cols].head(n)

    def get_numerical_head(self, n=5):
        """Get head of numerical columns only"""
        if self.df is None or self.numerical_cols is None:
            return pd.DataFrame()
        return self.df[self.numerical_cols].head(n)

    def get_random_columns_sample(self, n=15):
        """Get a random sample of n columns"""
        if self.df is None:
            return pd.DataFrame()

        all_cols = list(self.df.columns)
        if len(all_cols) <= n:
            return self.df.copy()

        selected_cols = np.random.choice(all_cols, n, replace=False)
        return self.df[selected_cols].copy()