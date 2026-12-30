# components/tab1_loader.py - SIMPLIFIED VERSION
import dash
from dash import html, dash_table, dcc
import pandas as pd


def create_tab1_content(data_loader):
    """Create content for Tab 1: Data Loading"""

    # Get the data
    categorical_df = data_loader.get_categorical_head()
    numerical_df = data_loader.get_numerical_head()

    # Get column type counts for summary
    cat_count = len(data_loader.categorical_cols) if data_loader.categorical_cols else 0
    num_count = len(data_loader.numerical_cols) if data_loader.numerical_cols else 0
    total_cols = cat_count + num_count

    return html.Div([
        html.Div([
            html.Div([
                html.Div([
                    html.H4("📊 Dataset Overview", className="card-header text-white bg-gradient-primary"),
                    html.Div([
                        # Stats Cards
                        html.Div([
                            html.Div([
                                html.Div([
                                    html.H5(f"{total_cols}",
                                            className="card-title text-center display-4 fw-bold text-primary mb-2"),
                                    html.P("Total Columns",
                                           className="text-muted text-center small text-uppercase mb-0")
                                ], className="card-body py-4"),
                            ], className="card border-primary border-2 shadow-sm h-100"),

                            html.Div([
                                html.Div([
                                    html.H5(f"{cat_count}",
                                            className="card-title text-center display-4 fw-bold text-success mb-2"),
                                    html.P("Categorical Columns",
                                           className="text-muted text-center small text-uppercase mb-0")
                                ], className="card-body py-4"),
                            ], className="card border-success border-2 shadow-sm h-100"),

                            html.Div([
                                html.Div([
                                    html.H5(f"{num_count}",
                                            className="card-title text-center display-4 fw-bold text-warning mb-2"),
                                    html.P("Numerical Columns",
                                           className="text-muted text-center small text-uppercase mb-0")
                                ], className="card-body py-4"),
                            ], className="card border-warning border-2 shadow-sm h-100"),
                        ], className="dataset-metrics-row"),

                        # Data Previews
                        html.Div([
                            html.H5("📋 Data Previews", className="mb-4 text-primary"),

                            # Categorical Preview
                            html.Div([
                                html.Div([
                                    html.H6("Categorical Columns Preview",
                                            className="mb-3 text-dark d-flex align-items-center"),
                                    html.Span(f"Showing {len(categorical_df.columns)} columns",
                                              className="badge bg-primary ms-2"),
                                ], className="d-flex justify-content-between align-items-center mb-3"),

                                html.Div([
                                    dash_table.DataTable(
                                        id='categorical-table',
                                        columns=[{"name": i, "id": i} for i in categorical_df.columns],
                                        data=categorical_df.to_dict('records'),
                                        page_size=10,
                                        page_current=0,
                                        page_action='native',
                                        style_table={
                                            'overflowX': 'auto',
                                            'borderRadius': '8px',
                                            'border': '1px solid var(--medium-gray)'
                                        },
                                        style_header={
                                            'backgroundColor': 'var(--primary-color)',
                                            'color': 'white',
                                            'fontWeight': 'bold',
                                            'fontFamily': "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
                                            'padding': '12px',
                                            'border': 'none'
                                        },
                                        style_cell={
                                            'textAlign': 'left',
                                            'padding': '10px',
                                            'fontFamily': "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
                                            'fontSize': '14px',
                                            'border': '1px solid var(--medium-gray)',
                                            'minWidth': '150px',
                                            'maxWidth': '300px',
                                            'whiteSpace': 'normal'
                                        },
                                        style_data_conditional=[
                                            {
                                                'if': {'row_index': 'odd'},
                                                'backgroundColor': 'var(--light-gray)'
                                            }
                                        ],
                                        filter_action='native',
                                        sort_action='native',
                                        sort_mode='multi',
                                    ),
                                ], className="table-container"),
                            ], className="mb-5"),

                            # Numerical Preview
                            html.Div([
                                html.Div([
                                    html.H6("Numerical Columns Preview",
                                            className="mb-3 text-dark d-flex align-items-center"),
                                    html.Span(f"Showing {len(numerical_df.columns)} columns",
                                              className="badge bg-success ms-2"),
                                ], className="d-flex justify-content-between align-items-center mb-3"),

                                html.Div([
                                    dash_table.DataTable(
                                        id='numerical-table',
                                        columns=[{"name": i, "id": i} for i in numerical_df.columns],
                                        data=numerical_df.to_dict('records'),
                                        page_size=10,
                                        page_current=0,
                                        page_action='native',
                                        style_table={
                                            'overflowX': 'auto',
                                            'borderRadius': '8px',
                                            'border': '1px solid var(--medium-gray)'
                                        },
                                        style_header={
                                            'backgroundColor': 'var(--success-color)',
                                            'color': 'white',
                                            'fontWeight': 'bold',
                                            'fontFamily': "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
                                            'padding': '12px',
                                            'border': 'none'
                                        },
                                        style_cell={
                                            'textAlign': 'right',
                                            'padding': '10px',
                                            'fontFamily': "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
                                            'fontSize': '14px',
                                            'border': '1px solid var(--medium-gray)',
                                            'minWidth': '150px',
                                            'maxWidth': '300px'
                                        },
                                        style_data_conditional=[
                                            {
                                                'if': {'row_index': 'odd'},
                                                'backgroundColor': 'var(--light-gray)'
                                            },
                                            {
                                                'if': {'column_type': 'numeric'},
                                                'textAlign': 'right'
                                            }
                                        ],
                                        filter_action='native',
                                        sort_action='native',
                                        sort_mode='multi',
                                    ),
                                ], className="table-container"),
                            ]),

                        ], className="card-body pt-4"),
                    ], className="card shadow-lg border-0"),
                ], className="col-12"),
            ], className="row"),
        ], className="container-fluid"),
    ])