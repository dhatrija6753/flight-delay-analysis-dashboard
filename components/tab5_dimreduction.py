# components/tab5_dimreduction.py
import dash
from dash import html, dash_table, dcc, Input, Output, State, callback_context
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px


def create_tab5_sidebar_controls(data_loader):
    """Create the PCA configuration controls panel (intended for the left sidebar)."""

    numerical_cols = data_loader.numerical_cols if data_loader.numerical_cols else []
    if len(numerical_cols) > 20:
        numerical_cols = numerical_cols[:20]

    return html.Div([
        html.Div([
            html.H5("PCA Configuration", className="mb-3"),

            html.Div([
                html.Label("Select Numerical Features:", className="form-label fw-bold"),
                dcc.Dropdown(
                    id='pca-columns',
                    options=[{'label': col, 'value': col} for col in numerical_cols],
                    value=numerical_cols[:5] if len(numerical_cols) >= 5 else numerical_cols,
                    multi=True,
                    placeholder="Select features for PCA...",
                    className="mb-3"
                ),
                html.Small("Select at least 2 numerical features", className="text-muted"),
            ], className="mb-3"),

            html.Div([
                html.Label("Number of Components:", className="form-label fw-bold"),
                dcc.Slider(
                    id='n-components',
                    min=2,
                    max=10,
                    step=1,
                    value=2,
                    marks={i: f'{i}' for i in range(2, 11)},
                    className="mb-2"
                ),
                html.Small("Number of principal components to compute", className="text-muted"),
            ], className="mb-3"),

            html.Div([
                html.Label("Preprocessing Options:", className="form-label fw-bold"),

                html.Div([
                    dcc.Checklist(
                        id='preprocessing-options',
                        options=[
                            {'label': ' Normalize Features (Standard Scaling)', 'value': 'normalize'},
                            {'label': ' Handle Missing Values', 'value': 'handle_missing'},
                            {'label': ' Remove Outliers (IQR method)', 'value': 'remove_outliers'}
                        ],
                        value=['normalize', 'handle_missing'],
                        className="mb-2"
                    ),
                ], className="mb-3"),

                html.Div([
                    html.Label("Outlier IQR Multiplier:", className="form-label"),
                    dcc.Slider(
                        id='outlier-threshold',
                        min=1,
                        max=3,
                        step=0.5,
                        value=1.5,
                        marks={i: f'{i}' for i in [1, 1.5, 2, 2.5, 3]},
                        className="mb-2"
                    ),
                ], className="mb-3", id='outlier-threshold-container', style={'display': 'none'}),
            ], className="mb-4"),

            html.Div([
                html.Button("Run PCA Analysis",
                            id="run-pca",
                            className="btn btn-primary btn-lg w-100 mb-2"),

                html.Button("Reset",
                            id="reset-pca",
                            className="btn btn-secondary w-100"),
            ], className="mt-3"),

            html.Div([
                html.H6("Variance Explained Summary", className="mt-4 mb-3"),
                html.Div(id='variance-summary', className="alert alert-info",
                         children="Run PCA to see variance explained summary.")
            ]),
        ], className="card p-3"),
    ], className="pca-sidebar-controls")


def create_tab5_main_content(data_loader):
    """Create the PCA results panel (charts + hidden details table)."""

    initial_fig = go.Figure()
    initial_fig.update_layout(
        title="Select columns and run PCA to see results",
        height=500,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    return html.Div([
        html.H3("Dimensionality Reduction (PCA)", className="mb-4"),
        html.P("Reduce dimensionality using Principal Component Analysis",
               className="text-muted mb-4"),

        html.Div([
            html.Div([
                html.H5("PCA Results Visualization", className="mb-3"),

                dcc.Tabs(id="pca-viz-tabs", value='scatter-tab', children=[
                    dcc.Tab(label='Scatter Plot', value='scatter-tab'),
                    dcc.Tab(label='Biplot', value='biplot-tab'),
                    dcc.Tab(label='Scree Plot', value='scree-tab'),
                    dcc.Tab(label='Loadings Plot', value='loadings-tab'),
                ], className="mb-3"),

                html.Div([
                    dcc.Graph(
                        id='pca-plot',
                        figure=initial_fig,
                        config={'displayModeBar': True}
                    ),
                ], className="mb-4"),

                html.Div(
                    id='pca-components-table',
                    className="table-responsive",
                    style={'display': 'none'}
                ),
            ], className="card p-3"),
        ], className="mb-4"),

        dcc.Store(id='pca-results-store'),
        dcc.Store(id='original-pca-data'),
    ], className="container-fluid")


def create_tab5_content(data_loader):
    """Create content for Tab 5: Dimensionality Reduction"""

    return create_tab5_main_content(data_loader)