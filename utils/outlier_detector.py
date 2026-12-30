# utils/outlier_detector.py
import pandas as pd
import numpy as np
from scipy import stats
from dash import html, dash_table, dcc, Input, Output, State, callback_context



class OutlierDetector:
    def __init__(self, df):
        self.df = df.copy()
        self.original_df = df.copy()
        self.outliers_info = {}
        self.cleaned_df = None

    def detect_outliers_iqr(self, columns, iqr_multiplier=1.5):
        """Detect outliers using IQR method"""
        outliers_info = {}

        for col in columns:
            if col not in self.df.columns or not pd.api.types.is_numeric_dtype(self.df[col]):
                continue

            data = self.df[col].dropna()
            if len(data) == 0:
                continue

            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1

            lower_bound = Q1 - iqr_multiplier * IQR
            upper_bound = Q3 + iqr_multiplier * IQR

            outliers_mask = (data < lower_bound) | (data > upper_bound)
            outliers = data[outliers_mask]

            outliers_info[col] = {
                'method': 'iqr',
                'iqr_multiplier': iqr_multiplier,
                'lower_bound': lower_bound,
                'upper_bound': upper_bound,
                'q1': Q1,
                'q3': Q3,
                'iqr': IQR,
                'n_outliers': len(outliers),
                'n_total': len(data),
                'outlier_percent': (len(outliers) / len(data)) * 100,
                'outlier_indices': outliers.index.tolist(),
                'outlier_values': outliers.tolist(),
                'mean': data.mean(),
                'std': data.std(),
                'min': data.min(),
                'max': data.max()
            }

        self.outliers_info = outliers_info
        return outliers_info

    def detect_outliers_zscore(self, columns, z_threshold=3):
        """Detect outliers using Z-score method"""
        if z_threshold is None:
            z_threshold = 3
        outliers_info = {}

        for col in columns:
            if col not in self.df.columns or not pd.api.types.is_numeric_dtype(self.df[col]):
                continue

            data = self.df[col].dropna()
            if len(data) == 0:
                continue

            mean_val = data.mean()
            std_val = data.std()
            z_scores = np.abs(stats.zscore(data, nan_policy='omit'))
            lower_bound = mean_val - (z_threshold * std_val)
            upper_bound = mean_val + (z_threshold * std_val)

            outliers_mask = z_scores > z_threshold
            outliers = data[outliers_mask]

            outliers_info[col] = {
                'method': 'zscore',
                'z_threshold': z_threshold,
                'lower_bound': lower_bound,
                'upper_bound': upper_bound,
                'n_outliers': len(outliers),
                'n_total': len(data),
                'outlier_percent': (len(outliers) / len(data)) * 100,
                'outlier_indices': outliers.index.tolist(),
                'outlier_values': outliers.tolist(),
                'mean': mean_val,
                'std': std_val,
                'min': data.min(),
                'max': data.max(),
                'z_scores_mean': z_scores.mean(),
                'z_scores_max': z_scores.max()
            }

        self.outliers_info = outliers_info
        return outliers_info

    def detect_outliers_percentile(self, columns, lower_percentile=1, upper_percentile=99):
        """Detect outliers using percentile method"""
        outliers_info = {}

        for col in columns:
            if col not in self.df.columns or not pd.api.types.is_numeric_dtype(self.df[col]):
                continue

            data = self.df[col].dropna()
            if len(data) == 0:
                continue

            lower_bound = np.percentile(data, lower_percentile)
            upper_bound = np.percentile(data, upper_percentile)

            outliers_mask = (data < lower_bound) | (data > upper_bound)
            outliers = data[outliers_mask]

            outliers_info[col] = {
                'method': 'percentile',
                'lower_percentile': lower_percentile,
                'upper_percentile': upper_percentile,
                'lower_bound': lower_bound,
                'upper_bound': upper_bound,
                'n_outliers': len(outliers),
                'n_total': len(data),
                'outlier_percent': (len(outliers) / len(data)) * 100,
                'outlier_indices': outliers.index.tolist(),
                'outlier_values': outliers.tolist(),
                'mean': data.mean(),
                'std': data.std(),
                'min': data.min(),
                'max': data.max()
            }

        self.outliers_info = outliers_info
        return outliers_info

    def remove_outliers(self, columns, method='iqr', **kwargs):
        """Remove detected outliers"""
        if method == 'iqr':
            outliers_info = self.detect_outliers_iqr(columns, kwargs.get('iqr_multiplier', 1.5))
        elif method == 'zscore':
            outliers_info = self.detect_outliers_zscore(columns, kwargs.get('z_threshold', 3))
        elif method == 'percentile':
            outliers_info = self.detect_outliers_percentile(
                columns,
                kwargs.get('lower_percentile', 1),
                kwargs.get('upper_percentile', 99)
            )
        else:
            raise ValueError(f"Unknown method: {method}")

        # Create cleaned dataframe by removing outliers
        outlier_indices = set()
        for col_info in outliers_info.values():
            outlier_indices.update(col_info['outlier_indices'])

        self.cleaned_df = self.df.drop(index=list(outlier_indices)).copy()

        return self.cleaned_df, outliers_info

    def get_statistics_html(self, outliers_info):
        """Generate HTML for outlier statistics"""
        if not outliers_info:
            return html.Div("No outliers detected.", className="alert alert-info")

        total_outliers = sum(info['n_outliers'] for info in outliers_info.values())
        total_rows = len(self.df)

        stats_html = [
            html.H6("Summary Statistics", className="mb-2"),
            html.Ul([
                html.Li(f"Total columns analyzed: {len(outliers_info)}"),
                html.Li(f"Total outliers detected: {total_outliers}"),
                html.Li(f"Total rows in dataset: {total_rows}"),
                html.Li(f"Percentage of outliers: {(total_outliers / (total_rows * len(outliers_info))) * 100:.2f}%"),
            ]),
            html.Hr(),
            html.H6("Column-wise Details", className="mb-2"),
        ]

        for col, info in outliers_info.items():
            lower_bound = info.get('lower_bound', None)
            upper_bound = info.get('upper_bound', None)
            if lower_bound is None or upper_bound is None:
                bounds_text = "N/A"
            else:
                bounds_text = f"[{lower_bound:.2f}, {upper_bound:.2f}]"

            stats_html.append(html.Div([
                html.Strong(f"{col}:"),
                html.Ul([
                    html.Li(f"Method: {info['method'].upper()}"),
                    html.Li(f"Outliers: {info['n_outliers']} ({info['outlier_percent']:.2f}%)"),
                    html.Li(f"Bounds: {bounds_text}"),
                    html.Li(f"Mean: {info['mean']:.2f}, Std: {info['std']:.2f}"),
                ])
            ], className="mb-2"))

        return html.Div(stats_html)

    def get_outliers_table(self, outliers_info):
        """Generate HTML table with outlier details"""
        if not outliers_info:
            return html.Div("No outliers detected.", className="alert alert-info")

        # Prepare table data
        table_data = []
        for col, info in outliers_info.items():
            lower_bound = info.get('lower_bound', None)
            upper_bound = info.get('upper_bound', None)
            if lower_bound is None or upper_bound is None:
                bounds_text = "N/A"
            else:
                bounds_text = f"[{lower_bound:.2f}, {upper_bound:.2f}]"

            for idx, value in zip(info['outlier_indices'], info['outlier_values']):
                std_val = info.get('std', 0)
                if std_val:
                    deviation = f"{(value - info['mean']) / std_val:.2f}σ"
                else:
                    deviation = "N/A"
                table_data.append({
                    'Column': col,
                    'Row Index': idx,
                    'Outlier Value': f"{value:.4f}",
                    'Method': info['method'].upper(),
                    'Bounds': bounds_text,
                    'Deviation': deviation
                })

        if not table_data:
            return html.Div("No outliers detected.", className="alert alert-info")

        # Create DataTable
        columns = [
            {"name": "Column", "id": "Column"},
            {"name": "Row Index", "id": "Row Index"},
            {"name": "Outlier Value", "id": "Outlier Value"},
            {"name": "Method", "id": "Method"},
            {"name": "Bounds", "id": "Bounds"},
            {"name": "Deviation", "id": "Deviation"},
        ]

        return dash_table.DataTable(
            id='outliers-table',
            columns=columns,
            data=table_data,
            page_size=10,
            style_table={'overflowX': 'auto'},
            style_header={
                'backgroundColor': 'rgb(240, 240, 240)',
                'fontWeight': 'bold'
            },
            style_cell={
                'textAlign': 'left',
                'padding': '8px'
            },
            sort_action="native",
            filter_action="native"
        )

    def reset(self):
        """Reset to original data"""
        self.df = self.original_df.copy()
        self.outliers_info = {}
        self.cleaned_df = None
        return self.df