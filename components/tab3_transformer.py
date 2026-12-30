# components/tab3_transformer.py
import dash
from dash import html, dash_table, dcc, Input, Output, State, callback_context
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats
from sklearn.preprocessing import StandardScaler, PowerTransformer
import warnings
# components/tab3_transformer.py - fix import at the top
# Change this:
# from components.tab3_transformer import create_tab3_content

# To this in layout.py:
def create_tab3_content(data_loader):
    """Create content for Tab 3: Data Transformation"""

    # Get numerical columns from the data loader
    numerical_cols = data_loader.numerical_cols if data_loader.numerical_cols else []

    # Take only first 20 numerical columns for better performance
    if len(numerical_cols) > 20:
        numerical_cols = numerical_cols[:20]

    # Create initial figures
    initial_fig = go.Figure()
    initial_fig.update_layout(
        title="Select columns and transformations to see visualizations",
        height=500,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    return create_tab3_main_content(data_loader)


def create_tab3_sidebar_controls(data_loader):
    """Create the Transformation controls panel (intended for the left sidebar)."""

    numerical_cols = data_loader.numerical_cols if data_loader.numerical_cols else []
    if len(numerical_cols) > 20:
        numerical_cols = numerical_cols[:20]

    return html.Div([
        html.Div([
            html.H5("Transformation Controls", className="mb-3"),

            html.Div([
                html.Label("Select Numerical Columns:", className="form-label fw-bold"),
                dcc.Dropdown(
                    id='transformation-columns',
                    options=[{'label': col, 'value': col} for col in numerical_cols],
                    value=numerical_cols[:3] if len(numerical_cols) >= 3 else numerical_cols,
                    multi=True,
                    placeholder="Select columns to transform...",
                    className="mb-3"
                ),
            ], className="mb-3"),

            html.Div([
                html.Label("Outlier Removal (IQR Method):", className="form-label fw-bold"),
                html.Div([
                    dcc.Slider(
                        id='outlier-slider',
                        min=0,
                        max=3,
                        step=0.5,
                        value=1.5,
                        marks={i: f'{i} IQR' for i in [0, 0.5, 1, 1.5, 2, 2.5, 3]},
                        className="mb-2"
                    ),
                    html.Small("IQR multiplier for outlier detection (0 = no outlier removal)",
                               className="text-muted"),
                ]),
            ], className="mb-4"),

            html.Div([
                html.Label("Select Transformation:", className="form-label fw-bold"),
                dcc.Dropdown(
                    id='transformation-method',
                    options=[
                        {'label': 'Log Transformation', 'value': 'log'},
                        {'label': 'Box-Cox Transformation', 'value': 'boxcox'},
                        {'label': 'Yeo-Johnson Transformation', 'value': 'yeojohnson'},
                        {'label': 'Standard Scaling (Z-score)', 'value': 'standard'},
                        {'label': 'Min-Max Scaling', 'value': 'minmax'},
                        {'label': 'Square Root', 'value': 'sqrt'},
                        {'label': 'Cube Root', 'value': 'cbrt'},
                        {'label': 'Reciprocal', 'value': 'reciprocal'},
                        {'label': 'Square', 'value': 'square'},
                        {'label': 'Cube', 'value': 'cube'}
                    ],
                    value='log',
                    clearable=False,
                    className="mb-3"
                ),
                html.Small("Note: Log and Box-Cox require positive values",
                           className="text-muted"),
            ], className="mb-3"),

            html.Button("Apply Transformation",
                        id="apply-transformation",
                        className="btn btn-primary btn-lg w-100"),

            html.Button("Reset",
                        id="reset-transformation",
                        className="btn btn-secondary w-100 mt-2"),
        ], className="card p-3"),
    ], className="transformation-sidebar-controls")


def create_tab3_main_content(data_loader):
    """Create the Transformation main panel (plot + stats + stores)."""

    initial_fig = go.Figure()
    initial_fig.update_layout(
        title="Select columns and transformations to see visualizations",
        height=500,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    return html.Div([
        html.H3("Data Transformation Dashboard", className="mb-4"),
        html.P("Apply various transformations to numerical columns and visualize the effects",
               className="text-muted mb-4"),

        html.Div([
            html.Div([
                html.H5("Visualization Results", className="mb-3"),

                html.Div(id='viz-container', children=[
                    dcc.Graph(
                        id='transformation-plot',
                        figure=initial_fig,
                        config={'displayModeBar': True}
                    )
                ]),

                html.Div([
                    html.H6("Transformation Statistics", className="mt-4 mb-3"),
                    html.Div(id='transformation-stats', className="table-responsive")
                ]),

            ], className="card p-3"),
        ], className="mb-4"),

        dcc.Store(id='transformed-data-store'),
        dcc.Store(id='original-data-store'),

    ], className="container-fluid")