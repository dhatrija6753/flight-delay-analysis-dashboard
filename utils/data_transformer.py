# utils/data_transformer.py
import pandas as pd
import numpy as np
from scipy import stats
from sklearn.preprocessing import StandardScaler, MinMaxScaler, PowerTransformer
import warnings
from dash import html, dcc, Input, Output, State, callback_context, no_update


warnings.filterwarnings('ignore')


class DataTransformer:
    def __init__(self, df):
        self.df = df.copy()
        self.original_df = df.copy()
        self.transformed_data = None
        self.transformation_info = {}

    def remove_outliers_iqr(self, columns, iqr_multiplier=1.5):
        """Remove outliers using IQR method"""
        if iqr_multiplier <= 0:
            return self.df.copy()

        df_clean = self.df.copy()

        for col in columns:
            if col in df_clean.columns and pd.api.types.is_numeric_dtype(df_clean[col]):
                Q1 = df_clean[col].quantile(0.25)
                Q3 = df_clean[col].quantile(0.75)
                IQR = Q3 - Q1

                lower_bound = Q1 - iqr_multiplier * IQR
                upper_bound = Q3 + iqr_multiplier * IQR

                # Remove outliers
                df_clean = df_clean[(df_clean[col] >= lower_bound) &
                                    (df_clean[col] <= upper_bound)]

        return df_clean

    def apply_transformation(self, columns, method='log', **kwargs):
        """Apply transformation to selected columns"""
        if not columns:
            return None, {}

        df_copy = self.df.copy()
        transformed_df = pd.DataFrame()
        transformation_info = {}

        for col in columns:
            if col not in df_copy.columns or not pd.api.types.is_numeric_dtype(df_copy[col]):
                continue

            original_data = df_copy[col].dropna()
            if len(original_data) == 0:
                continue

            transformed_col = None
            info = {
                'original_mean': original_data.mean(),
                'original_std': original_data.std(),
                'original_skew': original_data.skew(),
                'original_kurtosis': original_data.kurtosis(),
                'n_original': len(original_data),
                'transformation': method
            }

            try:
                if method == 'log':
                    # Log transformation (add small constant to handle zeros/negatives)
                    min_val = original_data.min()
                    if min_val <= 0:
                        constant = abs(min_val) + 1
                        transformed_col = np.log(original_data + constant)
                        info['constant_added'] = constant
                    else:
                        transformed_col = np.log(original_data)

                    info['transformed_mean'] = transformed_col.mean()
                    info['transformed_std'] = transformed_col.std()
                    info['transformed_skew'] = transformed_col.skew()
                    info['transformed_kurtosis'] = transformed_col.kurtosis()

                elif method == 'boxcox':
                    # Box-Cox transformation (requires positive values)
                    positive_data = original_data[original_data > 0]
                    if len(positive_data) > 0:
                        transformed_data, lambda_val = stats.boxcox(positive_data)
                        transformed_col = pd.Series(index=original_data.index, dtype=float)
                        transformed_col.loc[positive_data.index] = transformed_data
                        info['lambda'] = lambda_val
                        info['positive_values_only'] = True
                        info['transformed_mean'] = transformed_data.mean()
                        info['transformed_std'] = transformed_data.std()
                    else:
                        transformed_col = original_data
                        info['error'] = "No positive values for Box-Cox"

                elif method == 'yeojohnson':
                    # Yeo-Johnson transformation (handles positive and negative values)
                    transformer = PowerTransformer(method='yeo-johnson', standardize=False)
                    reshaped_data = original_data.values.reshape(-1, 1)
                    transformed_data = transformer.fit_transform(reshaped_data).flatten()
                    transformed_col = pd.Series(transformed_data, index=original_data.index)
                    info['lambdas'] = transformer.lambdas_.tolist()
                    info['transformed_mean'] = transformed_col.mean()
                    info['transformed_std'] = transformed_col.std()

                elif method == 'standard':
                    # Standard scaling (Z-score normalization)
                    scaler = StandardScaler()
                    reshaped_data = original_data.values.reshape(-1, 1)
                    transformed_data = scaler.fit_transform(reshaped_data).flatten()
                    transformed_col = pd.Series(transformed_data, index=original_data.index)
                    info['scaler_mean'] = scaler.mean_[0]
                    info['scaler_scale'] = scaler.scale_[0]

                elif method == 'minmax':
                    # Min-Max scaling
                    scaler = MinMaxScaler()
                    reshaped_data = original_data.values.reshape(-1, 1)
                    transformed_data = scaler.fit_transform(reshaped_data).flatten()
                    transformed_col = pd.Series(transformed_data, index=original_data.index)
                    info['scaler_min'] = scaler.data_min_[0]
                    info['scaler_range'] = scaler.data_range_[0]

                elif method == 'sqrt':
                    # Square root transformation
                    transformed_col = np.sqrt(np.abs(original_data)) * np.sign(original_data)
                    info['transformed_mean'] = transformed_col.mean()
                    info['transformed_std'] = transformed_col.std()

                elif method == 'cbrt':
                    # Cube root transformation
                    transformed_col = np.cbrt(original_data)
                    info['transformed_mean'] = transformed_col.mean()
                    info['transformed_std'] = transformed_col.std()

                elif method == 'reciprocal':
                    # Reciprocal transformation (avoid division by zero)
                    transformed_col = 1 / (original_data + 1e-10)
                    info['transformed_mean'] = transformed_col.mean()
                    info['transformed_std'] = transformed_col.std()

                elif method == 'square':
                    # Square transformation
                    transformed_col = original_data ** 2
                    info['transformed_mean'] = transformed_col.mean()
                    info['transformed_std'] = transformed_col.std()

                elif method == 'cube':
                    # Cube transformation
                    transformed_col = original_data ** 3
                    info['transformed_mean'] = transformed_col.mean()
                    info['transformed_std'] = transformed_col.std()

                else:
                    transformed_col = original_data
                    info['error'] = f"Unknown transformation: {method}"

                if transformed_col is not None:
                    transformed_df[col] = transformed_col
                    info['n_transformed'] = len(transformed_col.dropna())
                    info['success'] = True

            except Exception as e:
                transformed_col = original_data
                info['error'] = str(e)
                info['success'] = False

            transformation_info[col] = info

        self.transformed_data = transformed_df
        self.transformation_info = transformation_info

        return transformed_df, transformation_info

    def get_statistics_table(self, transformation_info):
        """Generate HTML table for transformation statistics"""
        if not transformation_info:
            return html.Div("No transformation applied yet.", className="alert alert-info")

        # Create table rows
        rows = []
        for col, info in transformation_info.items():
            row = html.Tr([
                html.Td(col, className="fw-bold"),
                html.Td(info.get('transformation', 'N/A')),
                html.Td(f"{info.get('original_mean', 0):.4f}"),
                html.Td(f"{info.get('original_std', 0):.4f}"),
                html.Td(f"{info.get('original_skew', 0):.4f}"),
                html.Td(f"{info.get('transformed_mean', 0):.4f}"),
                html.Td(f"{info.get('transformed_std', 0):.4f}"),
                html.Td(f"{info.get('transformed_skew', 0):.4f}" if 'transformed_skew' in info else "N/A"),
                html.Td("✓" if info.get('success', False) else "✗",
                        className="text-success" if info.get('success', False) else "text-danger"),
            ])
            rows.append(row)

        # Create table
        table = html.Table([
            html.Thead(
                html.Tr([
                    html.Th("Column"),
                    html.Th("Transformation"),
                    html.Th("Original Mean"),
                    html.Th("Original Std"),
                    html.Th("Original Skew"),
                    html.Th("Transformed Mean"),
                    html.Th("Transformed Std"),
                    html.Th("Transformed Skew"),
                    html.Th("Success"),
                ])
            ),
            html.Tbody(rows)
        ], className="table table-striped table-hover table-sm")

        return html.Div([
            html.P(f"Applied to {len(transformation_info)} column(s)",
                   className="text-muted mb-2"),
            table
        ])

    def reset(self):
        """Reset to original data"""
        self.df = self.original_df.copy()
        self.transformed_data = None
        self.transformation_info = {}
        return self.df