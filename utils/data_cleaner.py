# utils/data_cleaner.py
import pandas as pd
import numpy as np
from sklearn.impute import SimpleImputer


class DataCleaner:
    def __init__(self, df):
        self.df = df.copy()
        self.original_df = df.copy()

    def clean_categorical_column(self, column_name, method='Most frequent', constant_value=''):
        """Clean categorical column using specified method"""
        if column_name not in self.df.columns:
            return self.df

        if method == 'Most frequent':
            # Replace with mode (most frequent value)
            mode_value = self.df[column_name].mode()
            if not mode_value.empty:
                self.df[column_name].fillna(mode_value[0], inplace=True)

        elif method == 'Constant':
            # Replace with constant value
            if constant_value:
                self.df[column_name].fillna(constant_value, inplace=True)

        elif method == 'Remove rows':
            # Remove rows with NaN in this column
            self.df = self.df.dropna(subset=[column_name])

        return self.df

    def clean_numerical_column(self, column_name, method='Mean', constant_value=0):
        """Clean numerical column using specified method"""
        if column_name not in self.df.columns:
            return self.df

        if method == 'Mean':
            # Replace with mean
            mean_value = self.df[column_name].mean()
            self.df[column_name].fillna(mean_value, inplace=True)

        elif method == 'Median':
            # Replace with median
            median_value = self.df[column_name].median()
            self.df[column_name].fillna(median_value, inplace=True)

        elif method == 'Most frequent':
            # Replace with mode
            mode_value = self.df[column_name].mode()
            if not mode_value.empty:
                self.df[column_name].fillna(mode_value[0], inplace=True)

        elif method == 'Constant':
            # Replace with constant value
            self.df[column_name].fillna(constant_value, inplace=True)

        elif method == 'Remove rows':
            # Remove rows with NaN in this column
            self.df = self.df.dropna(subset=[column_name])

        return self.df

    def reset_data(self):
        """Reset to original data"""
        self.df = self.original_df.copy()
        return self.df

    def get_missing_info(self):
        """Get missing values information"""
        missing_info = {}
        for col in self.df.columns:
            missing_count = self.df[col].isnull().sum()
            missing_percent = (missing_count / len(self.df)) * 100
            missing_info[col] = {
                'missing_count': missing_count,
                'missing_percent': missing_percent,
                'dtype': str(self.df[col].dtype)
            }
        return missing_info

    # Add to utils/data_cleaner.py in the DataCleaner class
    def get_random_columns_sample(self, n=15):
        """Get a random sample of n columns from the current dataframe"""
        if self.df is None or len(self.df.columns) <= n:
            return self.df.copy()

        import numpy as np
        selected_cols = np.random.choice(self.df.columns, n, replace=False)
        return self.df[selected_cols].copy()


# Add to utils/data_cleaner.py in the DataCleaner class

def get_column_types(self):
    """Get categorical and numerical columns from current dataframe"""
    categorical_cols = []
    numerical_cols = []

    for col in self.df.columns:
        if self.df[col].dtype == 'object':
            categorical_cols.append(col)
        elif pd.api.types.is_numeric_dtype(self.df[col]):
            numerical_cols.append(col)

    return categorical_cols, numerical_cols


def get_data_summary(self):
    """Get comprehensive data summary"""
    summary = {
        'total_rows': len(self.df),
        'total_columns': len(self.df.columns),
        'categorical_cols': [],
        'numerical_cols': [],
        'missing_values': {}
    }

    categorical_cols, numerical_cols = self.get_column_types()
    summary['categorical_cols'] = categorical_cols
    summary['numerical_cols'] = numerical_cols

    # Get missing values info
    missing_info = self.get_missing_info()
    total_missing = sum(info['missing_count'] for info in missing_info.values())
    summary['total_missing'] = total_missing
    summary['missing_percent'] = (total_missing / (len(self.df) * len(self.df.columns))) * 100

    return summary