# utils/normality_analyzer.py
import pandas as pd
import numpy as np
from scipy import stats
from scipy.stats import shapiro, anderson, normaltest, kstest, jarque_bera
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from dash import html
import dash_table


class NormalityAnalyzer:
    def __init__(self, series=None):
        self.df = None
        self.original_df = None
        self.results = {}
        self.processed_data = None
        self.series = series

    def preprocess_data(self, column=None, remove_missing=True, remove_outliers=False,
                        iqr_threshold=1.5, log_transform=False, boxcox_transform=False):
        """Preprocess data for normality testing"""
        # Use the series if provided, otherwise use dataframe column
        if self.series is not None:
            data = self.series.copy()
        else:
            if column not in self.df.columns:
                return None
            data = self.df[column].copy()

        # Remove missing values
        if remove_missing:
            data = data.dropna()

        if len(data) == 0:
            return None

        # Aggressive sampling for performance - limit to 10000 points max
        if len(data) > 10000:
            data = data.sample(n=10000, random_state=0)

        # Remove outliers using IQR method
        if remove_outliers:
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - iqr_threshold * IQR
            upper_bound = Q3 + iqr_threshold * IQR
            data = data[(data >= lower_bound) & (data <= upper_bound)]

        # Apply transformations
        original_data = data.copy()

        if log_transform:
            # Log transformation (add constant for non-positive values)
            min_val = data.min()
            if min_val <= 0:
                constant = abs(min_val) + 1
                data = np.log(data + constant)
            else:
                data = np.log(data)

        elif boxcox_transform:
            # Box-Cox transformation (requires positive values)
            positive_data = data[data > 0]
            if len(positive_data) > 0:
                transformed_data, _ = stats.boxcox(positive_data)
                data = pd.Series(transformed_data, index=positive_data.index)

        self.processed_data = data
        return data, original_data

    def run_normality_tests(self, data, tests=['shapiro', 'anderson', 'dagostino']):
        """Run selected normality tests"""
        if data is None or len(data) < 3:
            return {}

        # Avoid slow / unstable behavior for very large N
        # (many tests are intended for smaller samples)
        data_for_tests = data
        if len(data_for_tests) > 2000:
            data_for_tests = data_for_tests.sample(n=2000, random_state=0)

        results = {}

        # Shapiro-Wilk Test
        if 'shapiro' in tests:
            try:
                stat, p_value = shapiro(data_for_tests)
                results['shapiro'] = {
                    'test': 'Shapiro-Wilk',
                    'statistic': stat,
                    'p_value': p_value,
                    'is_normal': p_value > 0.05,
                    'description': 'Tests for any departure from normality'
                }
            except Exception as e:
                results['shapiro'] = {
                    'test': 'Shapiro-Wilk',
                    'error': str(e)
                }

        # Anderson-Darling Test
        if 'anderson' in tests:
            try:
                result = anderson(data_for_tests, dist='norm')
                results['anderson'] = {
                    'test': 'Anderson-Darling',
                    'statistic': result.statistic,
                    'critical_values': result.critical_values,
                    'significance_levels': result.significance_level,
                    'is_normal': result.statistic < result.critical_values[2],  # Compare with 5% critical value
                    'description': 'Tests if data follows normal distribution'
                }
            except Exception as e:
                results['anderson'] = {
                    'test': 'Anderson-Darling',
                    'error': str(e)
                }

        # D'Agostino-Pearson Test
        if 'dagostino' in tests:
            try:
                stat, p_value = normaltest(data_for_tests)
                results['dagostino'] = {
                    'test': "D'Agostino-Pearson",
                    'statistic': stat,
                    'p_value': p_value,
                    'is_normal': p_value > 0.05,
                    'description': 'Tests skewness and kurtosis'
                }
            except Exception as e:
                results['dagostino'] = {
                    'test': "D'Agostino-Pearson",
                    'error': str(e)
                }

        # Kolmogorov-Smirnov Test
        if 'kolmogorov' in tests:
            try:
                # Compare with standard normal distribution
                normalized_data = (data_for_tests - data_for_tests.mean()) / data_for_tests.std()
                stat, p_value = kstest(normalized_data, 'norm')
                results['kolmogorov'] = {
                    'test': 'Kolmogorov-Smirnov',
                    'statistic': stat,
                    'p_value': p_value,
                    'is_normal': p_value > 0.05,
                    'description': 'Compares empirical distribution with normal'
                }
            except Exception as e:
                results['kolmogorov'] = {
                    'test': 'Kolmogorov-Smirnov',
                    'error': str(e)
                }

        # Jarque-Bera Test
        if 'jarque' in tests:
            try:
                stat, p_value = jarque_bera(data_for_tests)
                results['jarque'] = {
                    'test': 'Jarque-Bera',
                    'statistic': stat,
                    'p_value': p_value,
                    'is_normal': p_value > 0.05,
                    'description': 'Tests skewness and kurtosis'
                }
            except Exception as e:
                results['jarque'] = {
                    'test': 'Jarque-Bera',
                    'error': str(e)
                }

        self.results = results
        return results

    def get_descriptive_stats(self, data, original_data=None):
        """Get descriptive statistics for the data"""
        if data is None or len(data) == 0:
            return {}

        stats_dict = {
            'n': len(data),
            'mean': data.mean(),
            'std': data.std(),
            'variance': data.var(),
            'min': data.min(),
            '25%': data.quantile(0.25),
            'median': data.median(),
            '75%': data.quantile(0.75),
            'max': data.max(),
            'range': data.max() - data.min(),
            'iqr': data.quantile(0.75) - data.quantile(0.25),
            'skewness': data.skew(),
            'kurtosis': data.kurtosis(),
            'cv': (data.std() / data.mean() * 100) if data.mean() != 0 else np.nan
        }

        # Add outlier information if original data is provided
        if original_data is not None:
            Q1 = original_data.quantile(0.25)
            Q3 = original_data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR

            outliers = original_data[(original_data < lower_bound) | (original_data > upper_bound)]
            stats_dict['outliers_count'] = len(outliers)
            stats_dict['outliers_percent'] = (len(outliers) / len(original_data)) * 100
            stats_dict['lower_outlier_bound'] = lower_bound
            stats_dict['upper_outlier_bound'] = upper_bound

        return stats_dict

    def create_histogram_plot(self, data, column_name):
        """Create histogram with normal distribution overlay"""
        if data is None or len(data) == 0:
            return go.Figure()

        # Keep rendering lightweight by limiting the number of points used to
        # derive the histogram / summary. We pre-bin server-side to avoid
        # sending large arrays to the browser.
        series = data
        if len(series) > 5000:
            series = series.sample(n=5000, random_state=0)

        fig = go.Figure()

        # Create histogram (pre-binned) with fewer bins for speed
        hist_counts, bin_edges = np.histogram(series, bins=30, density=True)
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        fig.add_trace(go.Bar(
            x=bin_centers,
            y=hist_counts,
            name='Data',
            opacity=0.7,
            marker_color='blue'
        ))

        # Create simplified normal distribution overlay
        mean = float(series.mean())
        std = float(series.std())
        x_norm = np.linspace(float(series.min()), float(series.max()), 100)
        y_norm = stats.norm.pdf(x_norm, mean, std if std > 0 else 1e-9)

        fig.add_trace(go.Scatter(
            x=x_norm,
            y=y_norm,
            mode='lines',
            name='Normal Distribution',
            line=dict(color='red', width=2)
        ))

        # Simplified layout
        fig.update_layout(
            title=f"Histogram: {column_name}",
            height=300,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=True,
            bargap=0.1
        )

        fig.update_xaxes(title_text=column_name)
        fig.update_yaxes(title_text="Density")

        return fig

    def create_qq_plot(self, data, column_name):
        """Create Q-Q plot"""
        if data is None or len(data) == 0:
            return go.Figure()

        # Cap points for plotting to keep Plotly/React from freezing
        series = data
        if len(series) > 1000:
            series = series.sample(n=1000, random_state=0)

        # Calculate theoretical quantiles (simplified)
        sorted_data = np.sort(series)
        n = len(sorted_data)
        theoretical_quantiles = stats.norm.ppf(np.linspace(0.05, 0.95, n))  # Use narrower range

        # Simplified reference line
        slope, intercept, _, _, _ = stats.linregress(
            theoretical_quantiles, sorted_data
        )

        fig = go.Figure()

        # Add data points with smaller markers
        fig.add_trace(go.Scatter(
            x=theoretical_quantiles,
            y=sorted_data,
            mode='markers',
            name='Data Points',
            marker=dict(color='blue', size=3, opacity=0.5)
        ))

        # Add reference line
        ref_y = slope * theoretical_quantiles + intercept
        fig.add_trace(go.Scatter(
            x=theoretical_quantiles,
            y=ref_y,
            mode='lines',
            name='Reference Line',
            line=dict(color='red', width=1)
        ))

        # Simplified layout
        fig.update_layout(
            title=f"Q-Q Plot: {column_name}",
            height=300,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=True
        )

        fig.update_xaxes(title_text="Theoretical Quantiles")
        fig.update_yaxes(title_text="Sample Quantiles")

        return fig

    def create_box_plot(self, data, column_name):
        """Create box plot"""
        if data is None or len(data) == 0:
            return go.Figure()

        fig = go.Figure()

        fig.add_trace(go.Box(
            y=data,
            name=column_name,
            boxpoints='outliers',
            marker_color='blue',
            line_color='blue'
        ))

        fig.update_layout(
            title=f"Box Plot: {column_name}",
            height=400,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=False
        )

        fig.update_yaxes(title_text=column_name)

        return fig

    def create_ecdf_plot(self, data, column_name):
        """Create Empirical Cumulative Distribution Function plot"""
        if data is None or len(data) == 0:
            return go.Figure()

        # Calculate ECDF
        sorted_data = np.sort(data)
        n = len(sorted_data)
        y = np.arange(1, n + 1) / n

        # Calculate theoretical CDF
        x_norm = np.linspace(data.min(), data.max(), 1000)
        y_norm = stats.norm.cdf(x_norm, data.mean(), data.std())

        fig = go.Figure()

        # Add ECDF
        fig.add_trace(go.Scatter(
            x=sorted_data,
            y=y,
            mode='lines',
            name='ECDF',
            line=dict(color='blue', width=2)
        ))

        # Add theoretical CDF
        fig.add_trace(go.Scatter(
            x=x_norm,
            y=y_norm,
            mode='lines',
            name='Normal CDF',
            line=dict(color='red', width=2, dash='dash')
        ))

        fig.update_layout(
            title=f"ECDF Plot: {column_name}",
            height=400,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=True
        )

        fig.update_xaxes(title_text=column_name)
        fig.update_yaxes(title_text="Cumulative Probability")

        return fig

    def create_probability_plot(self, data, column_name):
        """Create probability plot"""
        if data is None or len(data) == 0:
            return go.Figure()

        fig = make_subplots(rows=1, cols=2,
                            subplot_titles=['Probability Plot', 'Detrended Plot'])

        # Regular probability plot
        sorted_data = np.sort(data)
        n = len(sorted_data)
        theoretical_quantiles = stats.norm.ppf(np.linspace(0.01, 0.99, n))

        fig.add_trace(go.Scatter(
            x=theoretical_quantiles,
            y=sorted_data,
            mode='markers',
            name='Data',
            marker=dict(color='blue', size=6, opacity=0.6)
        ), row=1, col=1)

        # Detrended plot (residuals)
        slope, intercept, _, _, _ = stats.linregress(theoretical_quantiles, sorted_data)
        fitted = intercept + slope * theoretical_quantiles
        residuals = sorted_data - fitted

        fig.add_trace(go.Scatter(
            x=theoretical_quantiles,
            y=residuals,
            mode='markers',
            name='Residuals',
            marker=dict(color='red', size=6, opacity=0.6)
        ), row=1, col=2)

        # Add zero line for detrended plot
        fig.add_hline(y=0, line_dash="dash", line_color="gray", row=1, col=2)

        fig.update_layout(
            title=f"Probability Plots: {column_name}",
            height=400,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=False
        )

        fig.update_xaxes(title_text="Theoretical Quantiles", row=1, col=1)
        fig.update_yaxes(title_text="Ordered Values", row=1, col=1)
        fig.update_xaxes(title_text="Theoretical Quantiles", row=1, col=2)
        fig.update_yaxes(title_text="Residuals", row=1, col=2)

        return fig

    def get_descriptive_stats_html(self, stats_dict):
        """Generate HTML table for descriptive statistics"""
        if not stats_dict:
            return html.Div("No descriptive statistics available.", className="alert alert-info")

        # Format statistics
        formatted_stats = {
            'Sample Size (n)': f"{stats_dict.get('n', 0):,}",
            'Mean': f"{stats_dict.get('mean', 0):.4f}",
            'Standard Deviation': f"{stats_dict.get('std', 0):.4f}",
            'Variance': f"{stats_dict.get('variance', 0):.4f}",
            'Minimum': f"{stats_dict.get('min', 0):.4f}",
            '25th Percentile (Q1)': f"{stats_dict.get('25%', 0):.4f}",
            'Median': f"{stats_dict.get('median', 0):.4f}",
            '75th Percentile (Q3)': f"{stats_dict.get('75%', 0):.4f}",
            'Maximum': f"{stats_dict.get('max', 0):.4f}",
            'Range': f"{stats_dict.get('range', 0):.4f}",
            'Interquartile Range (IQR)': f"{stats_dict.get('iqr', 0):.4f}",
            'Coefficient of Variation': f"{stats_dict.get('cv', 0):.2f}%",
            'Skewness': f"{stats_dict.get('skewness', 0):.4f}",
            'Kurtosis': f"{stats_dict.get('kurtosis', 0):.4f}",
        }

        # Add outlier stats if available
        if 'outliers_count' in stats_dict:
            formatted_stats['Outliers Count'] = f"{stats_dict['outliers_count']:,}"
            formatted_stats['Outliers Percentage'] = f"{stats_dict['outliers_percent']:.2f}%"

        # Create table rows
        rows = []
        for key, value in formatted_stats.items():
            # Color code skewness and kurtosis
            style = {}
            if key == 'Skewness':
                skew = stats_dict.get('skewness', 0)
                if abs(skew) > 1:
                    style = {'backgroundColor': '#ffcccc'}  # Light red for high skewness
                elif abs(skew) > 0.5:
                    style = {'backgroundColor': '#ffffcc'}  # Light yellow for moderate skewness

            if key == 'Kurtosis':
                kurt = stats_dict.get('kurtosis', 0)
                if abs(kurt) > 3:
                    style = {'backgroundColor': '#ffcccc'}  # Light red for high kurtosis

            rows.append(html.Tr([
                html.Td(key, className="fw-bold"),
                html.Td(value)
            ], style=style))

        # Create table
        table = html.Table([
            html.Thead(
                html.Tr([
                    html.Th("Statistic"),
                    html.Th("Value"),
                ])
            ),
            html.Tbody(rows)
        ], className="table table-striped table-hover table-sm")

        return html.Div([
            html.P(f"Statistics based on {stats_dict.get('n', 0):,} data points",
                   className="text-muted mb-2"),
            table
        ])

    def get_normality_results_html(self, test_results):
        """Generate HTML table for normality test results"""
        if not test_results:
            return html.Div("No normality test results available.", className="alert alert-info")

        # Create table data
        table_data = []
        for test_name, result in test_results.items():
            if 'error' in result:
                row = {
                    'Test': result['test'],
                    'Statistic': 'Error',
                    'P-value': result['error'],
                    'Result': 'Error',
                    'Interpretation': 'Test failed'
                }
            else:
                # Determine result based on test
                if test_name == 'anderson':
                    # Anderson-Darling has different interpretation
                    is_normal = result.get('is_normal', False)
                    result_text = 'Normal' if is_normal else 'Non-normal'
                    interpretation = f"A² = {result['statistic']:.4f}"
                else:
                    p_value = result.get('p_value', 1)
                    is_normal = result.get('is_normal', False)
                    result_text = 'Normal' if is_normal else 'Non-normal'
                    interpretation = f"p = {p_value:.4f}"

                row = {
                    'Test': result['test'],
                    'Statistic': f"{result.get('statistic', 0):.4f}",
                    'P-value': f"{result.get('p_value', 'N/A')}",
                    'Result': result_text,
                    'Interpretation': interpretation
                }

            table_data.append(row)

        # Color code rows based on results
        def get_row_style(result_text):
            if result_text == 'Normal':
                return {'backgroundColor': '#d4edda'}  # Light green
            elif result_text == 'Non-normal':
                return {'backgroundColor': '#f8d7da'}  # Light red
            elif result_text == 'Error':
                return {'backgroundColor': '#fff3cd'}  # Light yellow
            return {}

        # Create DataTable
        columns = [
            {"name": "Test", "id": "Test"},
            {"name": "Statistic", "id": "Statistic"},
            {"name": "P-value", "id": "P-value"},
            {"name": "Result", "id": "Result"},
            {"name": "Interpretation", "id": "Interpretation"},
        ]

        # Apply conditional formatting
        style_data_conditional = [
            {
                'if': {
                    'filter_query': '{Result} = "Normal"',
                },
                'backgroundColor': '#d4edda',
                'color': '#155724'
            },
            {
                'if': {
                    'filter_query': '{Result} = "Non-normal"',
                },
                'backgroundColor': '#f8d7da',
                'color': '#721c24'
            },
            {
                'if': {
                    'filter_query': '{Result} = "Error"',
                },
                'backgroundColor': '#fff3cd',
                'color': '#856404'
            }
        ]

        return dash_table.DataTable(
            id='normality-results-datatable',
            columns=columns,
            data=table_data,
            page_size=10,
            style_table={'overflowX': 'auto'},
            style_header={
                'backgroundColor': 'rgb(240, 240, 240)',
                'fontWeight': 'bold',
                'textAlign': 'center'
            },
            style_cell={
                'textAlign': 'center',
                'padding': '8px'
            },
            style_data_conditional=style_data_conditional,
            sort_action="native",
            filter_action="native"
        )

    def reset(self):
        """Reset to original data"""
        self.df = self.original_df.copy()
        self.results = {}
        self.processed_data = None
        return self.df