# components/tab4_outlier.py
import dash
from dash import html, dash_table, dcc, Input, Output, State, callback_context
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def create_tab4_sidebar_controls(data_loader):
    """Create the Outlier Detection controls panel (intended for the left sidebar)."""

    numerical_cols = data_loader.numerical_cols if data_loader.numerical_cols else []
    if len(numerical_cols) > 20:
        numerical_cols = numerical_cols[:20]

    return html.Div([
        html.Div([
            html.H5("Outlier Detection Controls", className="mb-3"),

            html.Div([
                html.Label("Select Numerical Columns:", className="form-label fw-bold"),
                dcc.Dropdown(
                    id='outlier-columns',
                    options=[{'label': col, 'value': col} for col in numerical_cols],
                    value=numerical_cols[:3] if len(numerical_cols) >= 3 else numerical_cols,
                    multi=True,
                    placeholder="Select columns for outlier detection...",
                    className="mb-3"
                ),
            ], className="mb-3"),

            html.Div([
                html.Label("Outlier Detection Method:", className="form-label fw-bold"),
                dcc.Dropdown(
                    id='outlier-method',
                    options=[
                        {'label': 'IQR Method (Recommended)', 'value': 'iqr'},
                        {'label': 'Z-Score Method', 'value': 'zscore'},
                        {'label': 'Percentile Method', 'value': 'percentile'}
                    ],
                    value='iqr',
                    clearable=False,
                    className="mb-3"
                ),
            ], className="mb-3"),

            html.Div([
                html.Label("IQR Multiplier Threshold:", className="form-label fw-bold"),
                dcc.Slider(
                    id='iqr-threshold',
                    min=0.5,
                    max=3,
                    step=0.1,
                    value=1.5,
                    marks={i: f'{i}' for i in [0.5, 1, 1.5, 2, 2.5, 3]},
                    className="mb-2"
                ),
                html.Div([
                    html.Small("Lower values detect more outliers", className="text-muted"),
                    html.Br(),
                    html.Small("Typical values: 1.5 (moderate), 3 (conservative)", className="text-muted")
                ]),
            ], className="mb-4"),

            html.Div([
                html.Label("Z-Score Threshold:", className="form-label fw-bold"),
                dcc.Slider(
                    id='zscore-threshold',
                    min=2,
                    max=4,
                    step=0.1,
                    value=3,
                    marks={i: f'{i}' for i in [2, 2.5, 3, 3.5, 4]},
                    className="mb-2"
                ),
                html.Small("Data points beyond ± threshold are outliers", className="text-muted"),
            ], className="mb-4", id='zscore-container', style={'display': 'none'}),

            html.Div([
                html.Label("Percentile Threshold:", className="form-label fw-bold"),
                dcc.RangeSlider(
                    id='percentile-threshold',
                    min=0,
                    max=100,
                    step=1,
                    value=[1, 99],
                    marks={0: '0%', 25: '25%', 50: '50%', 75: '75%', 100: '100%'},
                    className="mb-2"
                ),
                html.Small("Data outside these percentiles are outliers", className="text-muted"),
            ], className="mb-4", id='percentile-container', style={'display': 'none'}),

            html.Div([
                html.Button("Detect Outliers",
                            id="detect-outliers",
                            className="btn btn-primary btn-lg w-100 mb-2"),

                html.Button("Remove Outliers",
                            id="remove-outliers",
                            className="btn btn-warning w-100 mb-2"),

                html.Button("Reset",
                            id="reset-outliers",
                            className="btn btn-secondary w-100"),

            ], className="mt-3"),

            html.Div([
                html.H6("Outlier Statistics", className="mt-4 mb-3"),
                html.Div(id='outlier-stats', className="alert alert-info",
                         children="No outliers detected yet.")
            ]),
        ], className="card p-3"),
    ], className="outlier-sidebar-controls")


def create_tab4_main_content(data_loader):
    """Create the Outlier Detection main panel (charts + table)."""

    original_fig = go.Figure()
    original_fig.update_layout(
        title="Select columns to see original box plot",
        height=500,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    cleaned_fig = go.Figure()
    cleaned_fig.update_layout(
        title="Apply outlier removal to see cleaned box plot",
        height=500,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    return html.Div([
        html.H3("Outlier Detection and Removal", className="mb-4"),
        html.P("Detect and remove outliers using IQR method",
               className="text-muted mb-4"),

        html.Div([
            html.Div([
                html.H5("Visualization Results", className="mb-3"),

                dcc.Tabs(id="outlier-viz-tabs", value='boxplot-tab', children=[
                    dcc.Tab(label='Box Plot Comparison', value='boxplot-tab'),
                    dcc.Tab(label='Distribution Comparison', value='distribution-tab'),
                ], className="mb-3"),

                html.Div([
                    html.Div([
                        html.H6("Original Data (With Outliers)", className="mb-2 text-primary"),
                        dcc.Graph(
                            id='original-boxplot',
                            figure=original_fig,
                            config={'displayModeBar': True}
                        ),
                    ], className="col-lg-6"),

                    html.Div([
                        html.H6("Cleaned Data (Outliers Removed)", className="mb-2 text-success"),
                        dcc.Graph(
                            id='cleaned-boxplot',
                            figure=cleaned_fig,
                            config={'displayModeBar': True}
                        ),
                    ], className="col-lg-6"),
                ], className="row g-3"),
            ], className="card p-3"),
        ], className="mb-4"),

        html.Div([
            html.H5("Detected Outliers Details", className="mt-4 mb-3"),
            html.Div(id='outlier-table-container', className="table-responsive"),
        ], className="mt-4"),

        dcc.Store(id='original-outlier-data'),
        dcc.Store(id='cleaned-outlier-data'),
        dcc.Store(id='outlier-details'),
    ], className="container-fluid")


def create_tab4_content(data_loader):
    """Create content for Tab 4: Outlier Detection and Removal"""

    return create_tab4_main_content(data_loader)