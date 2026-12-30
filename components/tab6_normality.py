"""Tab 6: Normality Analysis components"""

from dash import html, dcc
from components.loading_spinner import create_flight_spinner, get_extended_spinner_css
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def create_tab6_sidebar_controls(data_loader):
    """Create the Normality configuration controls panel (intended for the left sidebar)."""

    numerical_cols = data_loader.numerical_cols if data_loader.numerical_cols else []

    # Keep the dropdown lightweight
    if len(numerical_cols) > 50:
        numerical_cols = numerical_cols[:50]

    return html.Div([
        html.Div([
            html.H5("Normality Test Configuration", className="mb-3"),

            html.Div([
                html.Label("Select Numerical Column:", className="form-label fw-bold"),
                dcc.Dropdown(
                    id='normality-column',
                    options=[{'label': col, 'value': col} for col in numerical_cols],
                    value=numerical_cols[0] if numerical_cols else None,
                    clearable=False,
                    placeholder="Select a column for normality test...",
                    className="mb-3"
                ),
                html.Small("Select a single numerical column", className="text-muted"),
            ], className="mb-3"),

            html.Div([
                html.Label("Select Normality Test:", className="form-label fw-bold"),
                dcc.Dropdown(
                    id='normality-tests',
                    options=[
                        {'label': 'Shapiro-Wilk Test', 'value': 'shapiro'},
                        {'label': 'Anderson-Darling Test', 'value': 'anderson'},
                        {'label': "D'Agostino-Pearson Test", 'value': 'dagostino'},
                        {'label': 'Kolmogorov-Smirnov Test', 'value': 'kolmogorov'},
                        {'label': 'Jarque-Bera Test', 'value': 'jarque'}
                    ],
                    value='shapiro',
                    clearable=False,
                    className="mb-3"
                ),
            ], className="mb-4"),

            html.Div([
                html.Label("Data Preprocessing:", className="form-label fw-bold"),
                dcc.Checklist(
                    id='normality-preprocessing',
                    options=[
                        {'label': ' Remove Missing Values', 'value': 'remove_missing'},
                        {'label': ' Remove Outliers (IQR)', 'value': 'remove_outliers'},
                        {'label': ' Apply Log Transformation', 'value': 'log_transform'},
                        {'label': ' Apply Box-Cox Transformation', 'value': 'boxcox_transform'}
                    ],
                    value=['remove_missing'],
                    className="mb-3"
                ),
            ], className="mb-4"),

            html.Div([
                html.Label("IQR Multiplier (for outlier removal):", className="form-label"),
                dcc.Slider(
                    id='normality-iqr-threshold',
                    min=1,
                    max=3,
                    step=0.5,
                    value=1.5,
                    marks={i: f'{i}' for i in [1, 1.5, 2, 2.5, 3]},
                    className="mb-2"
                ),
                html.Small("Only used if 'Remove Outliers' is checked", className="text-muted"),
            ], className="mb-4", id='normality-outlier-container'),

            html.Div([
                html.Button("Run Normality Analysis",
                            id="run-normality",
                            className="btn btn-primary btn-lg w-100 mb-2"),

                html.Button("Reset",
                            id="reset-normality",
                            className="btn btn-secondary w-100"),
            ], className="mt-3"),

        ], className="card p-3"),
    ], className="normality-sidebar-controls")


def create_tab6_main_content(data_loader):
    """Create the Normality main panel (plots + results)."""

    return html.Div([
        # Add CSS for loading spinner
        html.Div(get_extended_spinner_css(), style={'display': 'none'}),
        
        html.H3("Normality Analysis", className="mb-4"),
        html.P("Test data normality using statistical tests and visualizations",
               className="text-muted mb-4"),

        html.Div([
            html.Div([
                html.H5("Normality Visualizations", className="mb-3"),
                html.Div(
                    id='normality-plots-container',
                    className="alert alert-info",
                    children="Click 'Run Normality Analysis' to generate plots."
                ),
            ], className="card p-3", style={'position': 'relative'}),
        ], className="mb-4"),

        html.Div([
            html.H5("Normality Test Results", className="mt-4 mb-3"),
            html.Div(
                id='normality-results-container',
                className="alert alert-info",
                children="Click 'Run Normality Analysis' to generate results."
            ),
        ], className="mt-4"),
    ], className="container-fluid")


def create_tab6_content(data_loader):
    """Create content for Tab 6: Normality Analysis"""

    return create_tab6_main_content(data_loader)