# components/tab7_geographic.py
import dash
from dash import html, dash_table, dcc, Input, Output, State, callback_context
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px


def create_tab7_sidebar_controls():
    """Create the Geographic Map Configuration controls panel (intended for the left sidebar)."""

    return html.Div([
        html.Div([
            html.H5("Map Configuration", className="mb-3"),

            html.Div([
                html.Button("Generate Map",
                            id="generate-map",
                            className="btn btn-primary btn-lg w-100 mb-2"),

                html.Button("Start Animation",
                            id="start-animation",
                            className="btn btn-success w-100 mb-2"),

                html.Button("Pause Animation",
                            id="pause-animation",
                            className="btn btn-warning w-100 mb-2"),

                html.Button("Reset",
                            id="reset-map",
                            className="btn btn-secondary w-100"),
            ], className="mt-3"),

            html.Div([
                html.Small(
                    "Uses ORIGIN/DEST airport codes for coordinates when available. Color = Avg Arrival Delay, Bubble size = Avg Departure Delay.",
                    className="text-muted"
                )
            ], className="mt-3"),
        ], className="card p-3"),
    ], className="geographic-sidebar-controls")


def create_tab7_content(data_loader):
    """Create content for Tab 7: Geographic Visualization"""

    # Create initial empty map
    initial_fig = go.Figure()
    initial_fig.update_layout(
        title="Average Arrival & Departure Delay by Airport (Animated by Year)",
        height=600,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        geo=dict(
            scope='usa',
            projection=go.layout.geo.Projection(type='albers usa'),
            showland=True,
            landcolor='rgb(243, 243, 243)',
            countrycolor='rgb(204, 204, 204)',
        )
    )

    return html.Div([
        html.H3("Geographic Visualization", className="mb-4"),
        html.P("Bubble map of average delays by airport (ARR vs DEP) over years.",
               className="text-muted mb-4"),

        # Map + animation + stats
        html.Div([
            html.Div([
                html.H5("US Flight Delays Map", className="mb-3"),

                html.Div([
                    dcc.Graph(
                        id='us-map',
                        figure=initial_fig,
                        config={'displayModeBar': True, 'scrollZoom': True}
                    ),
                ], className="mb-3"),

                html.Div([
                    html.H6("Animation Timeline", className="mb-2"),
                    dcc.Slider(
                        id='time-slider',
                        min=0,
                        max=100,
                        step=1,
                        value=0,
                        marks=None,
                        className="mb-2",
                        disabled=True
                    ),

                    html.Div([
                        html.Button("⏮", id="rewind-btn", className="btn btn-outline-secondary btn-sm me-1"),
                        html.Button("⏪", id="backward-btn", className="btn btn-outline-secondary btn-sm me-1"),
                        html.Button("⏸", id="play-pause-btn", className="btn btn-outline-primary btn-sm me-1"),
                        html.Button("⏩", id="forward-btn", className="btn btn-outline-secondary btn-sm me-1"),
                        html.Button("⏭", id="fast-forward-btn", className="btn btn-outline-secondary btn-sm"),

                        html.Span(id='current-time', className="ms-3 fw-bold"),
                        html.Span(" / ", className="mx-1"),
                        html.Span(id='total-time', className="fw-bold"),

                        dcc.Interval(
                            id='animation-interval',
                            interval=1000,  # Update every second
                            n_intervals=0,
                            disabled=True
                        ),
                    ], className="d-flex align-items-center mt-2"),

                    html.Div([
                        html.Label("Animation Speed:", className="form-label small me-2"),
                        dcc.Slider(
                            id='animation-speed',
                            min=0.1,
                            max=5,
                            step=0.1,
                            value=1,
                            marks={0.5: 'Slow', 1: 'Normal', 2: 'Fast', 3: 'Very Fast'},
                            className="mb-2"
                        ),
                    ], className="mt-3"),

                ], className="card p-3", id='animation-controls'),

                html.Div([
                    html.H6("Map Statistics", className="mb-2"),
                    html.Div(id='map-statistics', className="alert alert-info",
                             children="Generate map to see statistics."),
                ], className="mt-3"),
            ], className="card p-3"),
        ], className="mb-4"),

        # City/Airport Details Table
        html.Div([
            html.H5("City/Airport Details", className="mt-4 mb-3"),
            html.Div(id='city-details-table', className="table-responsive"),
        ], className="mt-4"),

        # Hidden storage
        dcc.Store(id='map-data-store'),
        dcc.Store(id='time-frames-store'),
        dcc.Store(id='animation-state', data={'playing': False, 'current_frame': 0}),

    ], className="container-fluid")