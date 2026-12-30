# components/tab2_cleaner.py
import dash
from dash import html, dash_table, dcc, Input, Output, State, callback_context
import pandas as pd
import numpy as np
from dash.exceptions import PreventUpdate


def create_tab2_sidebar_controls():
    """Create the Data Cleaning controls panel (intended for the left sidebar)."""

    return html.Div([
        html.Div([
            html.H5("🔧 Data Cleaning Controls", className="mb-4 text-primary border-bottom pb-2"),

            dcc.Tabs(id="cleaning-tabs", value='categorical-tab', children=[
                dcc.Tab(
                    label='Categorical Cleaning',
                    value='categorical-tab',
                    className='cleaning-tab',
                    selected_className='cleaning-tab--selected'
                ),
                dcc.Tab(
                    label='Numerical Cleaning',
                    value='numerical-tab',
                    className='cleaning-tab',
                    selected_className='cleaning-tab--selected'
                ),
            ], className="cleaning-tabs mb-4"),

            html.Div(id='cleaning-tabs-content'),
        ], className="card p-3"),
    ])


def create_tab2_content(data_loader, data_cleaner):
    """Create content for Tab 2: Data Cleaning"""

    # Get random sample of columns from data_loader
    sample_df = data_loader.get_random_columns_sample(15)

    # Update the data_cleaner with this sample (we'll pass the cleaner instance)
    data_cleaner.df = sample_df.copy()
    data_cleaner.original_df = sample_df.copy()

    # Get missing values information
    missing_info = data_cleaner.get_missing_info()

    # Prepare column type information
    categorical_cols = []
    numerical_cols = []

    for col in sample_df.columns:
        if sample_df[col].dtype == 'object':
            categorical_cols.append(col)
        elif pd.api.types.is_numeric_dtype(sample_df[col]):
            numerical_cols.append(col)

    return html.Div([
        html.Div([
            html.Div([
                html.Div([
                    html.H4("🧹 Data Cleaning Dashboard", className="card-header text-white bg-gradient-primary"),
                    html.Div([
                        # Missing Values Summary Card
                        html.Div([
                            html.Div([
                                html.H5("📊 Missing Values Summary", className="mb-4 text-primary border-bottom pb-2"),
                                html.Div([
                                    dash_table.DataTable(
                                        id='missing-summary',
                                        columns=[
                                            {"name": "Column", "id": "column"},
                                            {"name": "Missing Count", "id": "missing_count"},
                                            {"name": "Missing %", "id": "missing_percent"},
                                            {"name": "Data Type", "id": "dtype"}
                                        ],
                                        data=[
                                            {
                                                "column": col,
                                                "missing_count": info['missing_count'],
                                                "missing_percent": f"{info['missing_percent']:.2f}%",
                                                "dtype": info['dtype']
                                            }
                                            for col, info in missing_info.items()
                                        ],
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
                                            'textAlign': 'center',
                                            'padding': '10px',
                                            'fontFamily': "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
                                            'fontSize': '14px',
                                            'border': '1px solid var(--medium-gray)'
                                        },
                                        style_data_conditional=[
                                            {
                                                'if': {'row_index': 'odd'},
                                                'backgroundColor': 'var(--light-gray)'
                                            },
                                            {
                                                'if': {'filter_query': '{Missing %} > 20'},
                                                'backgroundColor': 'rgba(220, 53, 69, 0.1)',
                                                'color': 'var(--danger-color)',
                                                'fontWeight': 'bold'
                                            },
                                            {
                                                'if': {'filter_query': '{Missing %} > 0 && {Missing %} <= 5'},
                                                'backgroundColor': 'rgba(40, 167, 69, 0.1)',
                                                'color': 'var(--success-color)'
                                            }
                                        ],
                                        filter_action='native',
                                        sort_action='native',
                                        sort_mode='multi',
                                        sort_by=[{'column_id': 'Missing %', 'direction': 'desc'}],
                                    ),
                                ], className="table-container"),
                            ], className="card-body"),
                        ], className="card shadow-sm mb-5"),

                        # Random Sample and Cleaning Controls in two columns
                        html.Div([
                            # Left Column - Random Sample
                            html.Div([
                                html.Div([
                                    html.H5("🎲 Random 15 Columns Sample", className="mb-4 text-primary"),
                                    html.Div([
                                        html.Button("🔄 Refresh Sample",
                                                    id="refresh-sample",
                                                    className="btn btn-outline-primary w-100 mb-3"),
                                        html.Div([
                                            dash_table.DataTable(
                                                id='random-sample-table',
                                                columns=[{"name": i, "id": i} for i in sample_df.columns],
                                                data=sample_df.head(10).to_dict('records'),
                                                page_size=10,
                                                page_current=0,
                                                page_action='native',
                                                style_table={
                                                    'overflowX': 'auto',
                                                    'borderRadius': '8px',
                                                    'border': '1px solid var(--medium-gray)'
                                                },
                                                style_header={
                                                    'backgroundColor': 'var(--info-color)',
                                                    'color': 'white',
                                                    'fontWeight': 'bold',
                                                    'fontFamily': "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
                                                    'padding': '12px',
                                                    'border': 'none'
                                                },
                                                style_cell={
                                                    'textAlign': 'left',
                                                    'padding': '8px',
                                                    'fontFamily': "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
                                                    'fontSize': '13px',
                                                    'border': '1px solid var(--medium-gray)',
                                                    'whiteSpace': 'normal',
                                                    'height': 'auto',
                                                    'minWidth': '120px',
                                                    'maxWidth': '200px'
                                                },
                                                style_data_conditional=[
                                                    {
                                                        'if': {'row_index': 'odd'},
                                                        'backgroundColor': 'var(--light-gray)'
                                                    }
                                                ],
                                                style_data={
                                                    'whiteSpace': 'normal',
                                                    'height': 'auto',
                                                    'lineHeight': '15px'
                                                },
                                                css=[{
                                                    'selector': '.dash-spreadsheet td div',
                                                    'rule': '''
                                                        line-height: 15px;
                                                        max-height: 30px; min-height: 30px;
                                                        padding: 5px;
                                                        display: -webkit-box;
                                                        -webkit-line-clamp: 2;
                                                        -webkit-box-orient: vertical;
                                                        overflow: hidden;
                                                    '''
                                                }],
                                                filter_action='native',
                                                sort_action='native',
                                                sort_mode='multi',
                                            ),
                                        ], className="table-container"),
                                    ]),
                                ], className="card-body"),
                            ], className="col-md-6"),

                            # Right Column - Quick Stats
                            html.Div([
                                html.Div([
                                    html.H5("📈 Data Statistics", className="mb-4 text-primary"),
                                    html.Div([
                                        html.Div([
                                            html.Div([
                                                html.H6("Total Rows", className="text-muted small text-uppercase mb-1"),
                                                html.H4(f"{len(sample_df):,}", className="fw-bold text-primary mb-0")
                                            ], className="card-body text-center"),
                                        ], className="card border-primary border-2 mb-3"),

                                        html.Div([
                                            html.Div([
                                                html.H6("Categorical Columns",
                                                        className="text-muted small text-uppercase mb-1"),
                                                html.H4(f"{len(categorical_cols)}",
                                                        className="fw-bold text-success mb-0")
                                            ], className="card-body text-center"),
                                        ], className="card border-success border-2 mb-3"),

                                        html.Div([
                                            html.Div([
                                                html.H6("Numerical Columns",
                                                        className="text-muted small text-uppercase mb-1"),
                                                html.H4(f"{len(numerical_cols)}", className="fw-bold text-warning mb-0")
                                            ], className="card-body text-center"),
                                        ], className="card border-warning border-2 mb-3"),

                                        html.Div([
                                            html.Div([
                                                html.H6("Total Missing",
                                                        className="text-muted small text-uppercase mb-1"),
                                                html.H4(
                                                    f"{sum(info['missing_count'] for info in missing_info.values()):,}",
                                                    className="fw-bold text-danger mb-0"
                                                )
                                            ], className="card-body text-center"),
                                        ], className="card border-danger border-2"),
                                    ], className="dataset-metrics-row"),
                                ], className="card-body"),
                            ], className="col-md-6"),
                        ], className="row mb-5"),
                    ], className="card shadow-lg border-0"),
                ], className="col-12"),
            ], className="row"),
        ], className="container-fluid"),

        # Hidden divs for cleaning forms
        html.Div(id='categorical-cleaning-form', style={'display': 'none'}, children=[
            html.Div([
                html.Div([
                    html.H6("Categorical Column Cleaning", className="mb-3 text-dark"),
                    html.Div([
                        html.Div([
                            html.Label("Select Categorical Column:", className="form-label fw-bold text-primary"),
                            dcc.Dropdown(
                                id='cat-column-dropdown',
                                options=[{'label': col, 'value': col} for col in categorical_cols],
                                value=categorical_cols[0] if categorical_cols else None,
                                clearable=False,
                                className="mb-3"
                            ),
                        ], className="col-md-6 mb-3"),

                        html.Div([
                            html.Label("Select Cleaning Method:", className="form-label fw-bold text-primary"),
                            dcc.Dropdown(
                                id='cat-method-dropdown',
                                options=[
                                    {'label': 'Most frequent (Mode)', 'value': 'Most frequent'},
                                    {'label': 'Constant Value', 'value': 'Constant'},
                                    {'label': 'Remove Rows', 'value': 'Remove rows'}
                                ],
                                value='Most frequent',
                                clearable=False,
                                className="mb-3"
                            ),
                        ], className="col-md-6 mb-3"),
                    ], className="row"),

                    html.Div([
                        html.Label("Constant Value (if method is 'Constant'):",
                                   className="form-label fw-bold text-primary"),
                        dcc.Input(
                            id='cat-constant-value',
                            type='text',
                            placeholder='Enter constant value...',
                            className="form-control mb-3",
                            style={'display': 'none'}
                        ),
                    ], id='cat-constant-container', className="mb-3"),

                    html.Div([
                        html.Button("✅ Apply Cleaning",
                                    id="apply-cat-cleaning",
                                    className="btn btn-primary me-2 px-4 py-2"),
                        html.Button("🔄 Reset",
                                    id="reset-cat-cleaning",
                                    className="btn btn-outline-secondary px-4 py-2"),
                    ], className="d-flex justify-content-start"),

                    html.Div(id='cat-cleaning-result', className="mt-3"),
                ], className="card-body"),
            ], className="card border-primary"),
        ]),

        html.Div(id='numerical-cleaning-form', style={'display': 'none'}, children=[
            html.Div([
                html.Div([
                    html.H6("Numerical Column Cleaning", className="mb-3 text-dark"),
                    html.Div([
                        html.Div([
                            html.Label("Select Numerical Column:", className="form-label fw-bold text-primary"),
                            dcc.Dropdown(
                                id='num-column-dropdown',
                                options=[{'label': col, 'value': col} for col in numerical_cols],
                                value=numerical_cols[0] if numerical_cols else None,
                                clearable=False,
                                className="mb-3"
                            ),
                        ], className="col-md-6 mb-3"),

                        html.Div([
                            html.Label("Select Cleaning Method:", className="form-label fw-bold text-primary"),
                            dcc.Dropdown(
                                id='num-method-dropdown',
                                options=[
                                    {'label': 'Mean Imputation', 'value': 'Mean'},
                                    {'label': 'Median Imputation', 'value': 'Median'},
                                    {'label': 'Most Frequent (Mode)', 'value': 'Most frequent'},
                                    {'label': 'Constant Value', 'value': 'Constant'},
                                    {'label': 'Remove Rows', 'value': 'Remove rows'}
                                ],
                                value='Mean',
                                clearable=False,
                                className="mb-3"
                            ),
                        ], className="col-md-6 mb-3"),
                    ], className="row"),

                    html.Div([
                        html.Label("Constant Value (if method is 'Constant'):",
                                   className="form-label fw-bold text-primary"),
                        dcc.Input(
                            id='num-constant-value',
                            type='number',
                            placeholder='Enter constant value...',
                            className="form-control mb-3",
                            style={'display': 'none'}
                        ),
                    ], id='num-constant-container', className="mb-3"),

                    html.Div([
                        html.Button("✅ Apply Cleaning",
                                    id="apply-num-cleaning",
                                    className="btn btn-primary me-2 px-4 py-2"),
                        html.Button("🔄 Reset All",
                                    id="reset-all-cleaning",
                                    className="btn btn-outline-danger px-4 py-2"),
                    ], className="d-flex justify-content-start"),

                    html.Div(id='num-cleaning-result', className="mt-3"),
                ], className="card-body"),
            ], className="card border-primary"),
        ]),
    ])


# Add this callback to your app.py for tab switching:
