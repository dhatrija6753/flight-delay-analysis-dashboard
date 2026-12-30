# app.py
import dash
from dash import html, dcc, Input, Output, State, callback_context, no_update, clientside_callback
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from plotly.colors import qualitative
from scipy import stats
from dash.exceptions import PreventUpdate
import json

# Import custom modules
import config
from utils.data_loader import DataLoader
from utils.data_cleaner import DataCleaner
from utils.data_transformer import DataTransformer
from components.layout import create_layout
from components.tab1_loader import create_tab1_content
from components.tab2_cleaner import create_tab2_content, create_tab2_sidebar_controls
from components.tab3_transformer import create_tab3_content, create_tab3_sidebar_controls
from components.tab4_outlier import create_tab4_content, create_tab4_sidebar_controls
from utils.outlier_detector import OutlierDetector
from components.tab5_dimreduction import create_tab5_content, create_tab5_sidebar_controls
from utils.pca_analyzer import PCAAnalyzer
from components.tab6_normality import create_tab6_content, create_tab6_sidebar_controls
from utils.normality_analyzer import NormalityAnalyzer
from components.tab7_geographic import create_tab7_content, create_tab7_sidebar_controls
from utils.geographic_analyzer import GeographicAnalyzer
from components.landing_page import create_landing_page, landing_page_css
from components.loading_spinner import create_flight_spinner

# app.py - Add these imports and initialization
import plotly.io as pio
from assets.chart_styles import (
    create_chart_template,
    format_chart,
    create_delay_gradient_colorscale,
    COLOR_PALETTES
)

# Set global chart template
pio.templates['flight_delay'] = create_chart_template()
pio.templates.default = 'flight_delay'

# Custom CSS classes for consistent styling
external_stylesheets = [
    'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css',
    '/assets/style.css'
]

app = dash.Dash(__name__,
                suppress_callback_exceptions=True,
                external_stylesheets=external_stylesheets)
server = app.server

# Initialize the app
# app = dash.Dash(__name__, suppress_callback_exceptions=True)
app.title = "Flight Delay Analysis Dashboard"

# Initialize data loader and cleaner
data_loader = DataLoader()
data_loader.load_data()  # Load data on startup

# For Tab 2, we'll use a sample of the data
sample_df = data_loader.get_random_columns_sample(15)
data_cleaner = DataCleaner(sample_df)

# Set up the app layout with landing page
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    html.Div(id='page-content')
])


# Landing page layout
landing_layout = html.Div([
    create_landing_page(),
    html.Div(landing_page_css(), style={'display': 'none'})
], className="landing-container")


# Main app layout
main_layout = create_layout(data_loader, data_cleaner)


app.validation_layout = html.Div([
    landing_layout,
    main_layout,
    create_tab1_content(data_loader),
    create_tab2_content(data_loader, data_cleaner),
    create_tab2_sidebar_controls(),
    create_tab3_content(data_loader),
    create_tab3_sidebar_controls(data_loader),
    create_tab4_content(data_loader),
    create_tab4_sidebar_controls(data_loader),
    create_tab5_content(data_loader),
    create_tab5_sidebar_controls(data_loader),
    create_tab6_content(data_loader),
    create_tab6_sidebar_controls(data_loader),
    create_tab7_content(data_loader),
    create_tab7_sidebar_controls(),
])


# URL routing callback
@app.callback(
    Output('page-content', 'children'),
    [Input('url', 'pathname')]
)
def display_page(pathname):
    # Show landing page by default or when at root
    if pathname is None or pathname == '/':
        return landing_layout
    # Show main dashboard
    elif pathname == '/dashboard':
        return main_layout
    else:
        return landing_layout


# Handle enter button click
@app.callback(
    Output('url', 'pathname'),
    [Input('enter-button', 'n_clicks')],
    prevent_initial_call=True
)
def enter_dashboard(n_clicks):
    if n_clicks and n_clicks > 0:
        return '/dashboard'
    return '/'


@app.callback(
    [Output('tabs-content', 'children'),
     Output('sidebar-extra', 'children')],
    [Input('tabs', 'value')]
)
def render_content(tab):
    if tab == 'tab-1':
        return create_tab1_content(data_loader), html.Div()
    elif tab == 'tab-2':
        return create_tab2_content(data_loader, data_cleaner), create_tab2_sidebar_controls()
    elif tab == 'tab-3':
        return create_tab3_content(data_loader), create_tab3_sidebar_controls(data_loader)
    elif tab == 'tab-4':
        return create_tab4_content(data_loader), create_tab4_sidebar_controls(data_loader)
    elif tab == 'tab-5':
        return create_tab5_content(data_loader), create_tab5_sidebar_controls(data_loader)
    elif tab == 'tab-6':
        return create_tab6_content(data_loader), create_tab6_sidebar_controls(data_loader)
    elif tab == 'tab-7':
        return create_tab7_content(data_loader), create_tab7_sidebar_controls()
    # Add more tabs here as needed
    return html.Div("Tab not found"), html.Div()


# Combined callback for all data cleaning operations
# Add to your app.py callbacks section

# Callback for cleaning tab switching (for the new styled version)
@app.callback(
    Output('cleaning-tabs-content', 'children'),
    [Input('cleaning-tabs', 'value')],
    [State('categorical-cleaning-form', 'children'),
     State('numerical-cleaning-form', 'children')]
)
def render_cleaning_tab(tab, cat_form, num_form):
    if tab == 'categorical-tab':
        # Extract the form from the hidden div
        return cat_form[0] if cat_form else html.Div("No categorical form available")
    elif tab == 'numerical-tab':
        # Extract the form from the hidden div
        return num_form[0] if num_form else html.Div("No numerical form available")
    return html.Div("Select a cleaning type")


# Updated callback to show/hide constant value inputs
@app.callback(
    [Output('cat-constant-value', 'style'),
     Output('num-constant-value', 'style')],
    [Input('cat-method-dropdown', 'value'),
     Input('num-method-dropdown', 'value')]
)
def toggle_constant_inputs(cat_method, num_method):
    cat_style = {'display': 'block', 'width': '100%'} if cat_method == 'Constant' else {'display': 'none'}
    num_style = {'display': 'block', 'width': '100%'} if num_method == 'Constant' else {'display': 'none'}
    return cat_style, num_style


# CATEGORICAL CLEANING CALLBACK
@app.callback(
    [Output('cat-cleaning-result', 'children'),
     Output('missing-summary', 'data', allow_duplicate=True),
     Output('random-sample-table', 'data', allow_duplicate=True),
     Output('random-sample-table', 'columns', allow_duplicate=True)],
    [Input('apply-cat-cleaning', 'n_clicks'),
     Input('reset-cat-cleaning', 'n_clicks')],
    [State('cat-column-dropdown', 'value'),
     State('cat-method-dropdown', 'value'),
     State('cat-constant-value', 'value')],
    prevent_initial_call=True
)
def handle_categorical_cleaning(cat_apply_clicks, cat_reset_clicks,
                               cat_column, cat_method, cat_constant):
    ctx = callback_context
    if not ctx.triggered:
        raise PreventUpdate

    button_id = ctx.triggered[0]['prop_id'].split('.')[0]

    global data_cleaner

    cat_result_msg = html.Div()

    if button_id == 'reset-cat-cleaning':
        data_cleaner.reset_data()
        cat_result_msg = html.Div([
            html.I(className="fas fa-undo me-2"),
            "Categorical data reset to original state."
        ], className="alert alert-info d-flex align-items-center")

    elif button_id == 'apply-cat-cleaning':
        if not cat_column or not cat_method:
            cat_result_msg = html.Div([
                html.I(className="fas fa-exclamation-triangle me-2"),
                "Please select a column and method."
            ], className="alert alert-warning d-flex align-items-center")
        else:
            try:
                data_cleaner.clean_categorical_column(cat_column, cat_method, cat_constant)
                cat_result_msg = html.Div([
                    html.I(className="fas fa-check-circle me-2"),
                    f"Applied categorical cleaning on '{cat_column}' using '{cat_method}'."
                ], className="alert alert-success d-flex align-items-center")
            except Exception as e:
                cat_result_msg = html.Div([
                    html.I(className="fas fa-times-circle me-2"),
                    f"Error applying categorical cleaning: {str(e)}"
                ], className="alert alert-danger d-flex align-items-center")
    else:
        raise PreventUpdate

    missing_info = data_cleaner.get_missing_info()
    table_data = data_cleaner.df.head(10).to_dict('records')
    columns = [{"name": i, "id": i} for i in data_cleaner.df.columns]
    missing_data = [
        {
            "column": col,
            "missing_count": info['missing_count'],
            "missing_percent": f"{info['missing_percent']:.2f}%",
            "dtype": info['dtype']
        }
        for col, info in missing_info.items()
    ]

    return cat_result_msg, missing_data, table_data, columns


# NUMERICAL CLEANING CALLBACK
@app.callback(
    [Output('num-cleaning-result', 'children'),
     Output('missing-summary', 'data', allow_duplicate=True),
     Output('random-sample-table', 'data', allow_duplicate=True),
     Output('random-sample-table', 'columns', allow_duplicate=True)],
    [Input('apply-num-cleaning', 'n_clicks'),
     Input('reset-all-cleaning', 'n_clicks')],
    [State('num-column-dropdown', 'value'),
     State('num-method-dropdown', 'value'),
     State('num-constant-value', 'value')],
    prevent_initial_call=True
)
def handle_numerical_cleaning(num_apply_clicks, num_reset_clicks,
                             num_column, num_method, num_constant):
    ctx = callback_context
    if not ctx.triggered:
        raise PreventUpdate

    button_id = ctx.triggered[0]['prop_id'].split('.')[0]

    global data_cleaner

    num_result_msg = html.Div()

    if button_id == 'reset-all-cleaning':
        data_cleaner.reset_data()
        num_result_msg = html.Div([
            html.I(className="fas fa-undo me-2"),
            "All data reset to original state."
        ], className="alert alert-info d-flex align-items-center")

    elif button_id == 'apply-num-cleaning':
        if not num_column or not num_method:
            num_result_msg = html.Div([
                html.I(className="fas fa-exclamation-triangle me-2"),
                "Please select a column and method."
            ], className="alert alert-warning d-flex align-items-center")
        else:
            try:
                if num_method == 'Constant':
                    try:
                        constant_value = float(num_constant) if num_constant is not None else 0
                    except (ValueError, TypeError):
                        constant_value = 0
                else:
                    constant_value = num_constant
                data_cleaner.clean_numerical_column(num_column, num_method, constant_value)
                num_result_msg = html.Div([
                    html.I(className="fas fa-check-circle me-2"),
                    f"Applied numerical cleaning on '{num_column}' using '{num_method}'."
                ], className="alert alert-success d-flex align-items-center")
            except ValueError:
                num_result_msg = html.Div([
                    html.I(className="fas fa-exclamation-triangle me-2"),
                    "Invalid constant value. Please enter a valid number."
                ], className="alert alert-danger d-flex align-items-center")
                # Return current data without changes
                missing_info = data_cleaner.get_missing_info()
                table_data = data_cleaner.df.head(10).to_dict('records')
                missing_data = [
                    {
                        "column": col,
                        "missing_count": info['missing_count'],
                        "missing_percent": f"{info['missing_percent']:.2f}%",
                        "dtype": info['dtype']
                    }
                    for col, info in missing_info.items()
                ]
                columns = [{"name": i, "id": i} for i in data_cleaner.df.columns]
                return num_result_msg, missing_data, table_data, columns
    else:
        raise PreventUpdate

    # Get updated data after cleaning operations
    missing_info = data_cleaner.get_missing_info()
    table_data = data_cleaner.df.head(10).to_dict('records')

    # Update columns for table
    columns = [{"name": i, "id": i} for i in data_cleaner.df.columns]

    # Update missing info table data
    missing_data = [
        {
            "column": col,
            "missing_count": info['missing_count'],
            "missing_percent": f"{info['missing_percent']:.2f}%",
            "dtype": info['dtype']
        }
        for col, info in missing_info.items()
    ]

    return num_result_msg, missing_data, table_data, columns


# Additional callback for updating dropdown options after sample refresh
# Separate callback for refreshing random sample
@app.callback(
    [Output('random-sample-table', 'columns', allow_duplicate=True),
     Output('random-sample-table', 'data', allow_duplicate=True),
     Output('cat-column-dropdown', 'options'),
     Output('cat-column-dropdown', 'value'),
     Output('num-column-dropdown', 'options'),
     Output('num-column-dropdown', 'value'),
     Output('missing-summary', 'data', allow_duplicate=True)],
    [Input('refresh-sample', 'n_clicks')],
    prevent_initial_call=True
)
def refresh_random_sample(n_clicks):
    if not n_clicks:
        raise PreventUpdate

    # Use global keyword to update the global data_cleaner
    global data_cleaner

    # Get new random sample
    new_sample = data_loader.get_random_columns_sample(15)
    data_cleaner = DataCleaner(new_sample)

    # Identify categorical and numerical columns in new sample
    cat_cols = []
    num_cols = []

    for col in new_sample.columns:
        if new_sample[col].dtype == 'object':
            cat_cols.append(col)
        elif pd.api.types.is_numeric_dtype(new_sample[col]):
            num_cols.append(col)

    # Update table columns and data
    columns = [{"name": i, "id": i} for i in new_sample.columns]
    data = new_sample.head(10).to_dict('records')

    # Update dropdown options
    cat_options = [{'label': col, 'value': col} for col in cat_cols]
    num_options = [{'label': col, 'value': col} for col in num_cols]

    cat_value = cat_cols[0] if cat_cols else None
    num_value = num_cols[0] if num_cols else None

    # Get missing info
    missing_info = data_cleaner.get_missing_info()
    missing_data = [
        {
            "column": col,
            "missing_count": info['missing_count'],
            "missing_percent": f"{info['missing_percent']:.2f}%",
            "dtype": info['dtype']
        }
        for col, info in missing_info.items()
    ]

    return columns, data, cat_options, cat_value, num_options, num_value, missing_data


# Updated callback for Tab 3 transformations:
@app.callback(
    [Output('transformation-plot', 'figure'),
     Output('transformation-stats', 'children'),
     Output('transformed-data-store', 'data'),
     Output('original-data-store', 'data')],
    [Input('apply-transformation', 'n_clicks'),
     Input('reset-transformation', 'n_clicks')],
    [State('transformation-columns', 'value'),
     State('outlier-slider', 'value'),
     State('transformation-method', 'value'),
     State('transformed-data-store', 'data'),
     State('original-data-store', 'data')]
)
def handle_transformations(apply_clicks, reset_clicks,
                           selected_cols, iqr_multiplier, method,
                           transformed_store, original_store):
    ctx = callback_context
    if not ctx.triggered:
        raise PreventUpdate

    button_id = ctx.triggered[0]['prop_id'].split('.')[0]

    # Create a new transformer instance for this operation
    transformer = DataTransformer(data_loader.df.copy())

    if button_id == 'reset-transformation':
        # Reset transformer
        transformer.reset()

        fig = go.Figure()
        fig.update_layout(
            title="Transformation reset. Select columns and apply new transformation.",
            height=500
        )
        return fig, "Transformation reset. Select columns and apply new transformation.", None, None

    if button_id == 'apply-transformation' and selected_cols:
        try:
            # Apply outlier removal first
            df_clean = transformer.remove_outliers_iqr(selected_cols, iqr_multiplier)
            transformer.df = df_clean

            # Apply transformation
            transformed_df, transformation_info = transformer.apply_transformation(
                selected_cols, method
            )

            if transformed_df is None or transformed_df.empty:
                fig = go.Figure()
                fig.update_layout(
                    title="No data to transform. Check column selection.",
                    height=500
                )
                return fig, "No data available for transformation.", None, None

            # Store data for visualizations
            original_data = df_clean[selected_cols].to_dict('records')
            transformed_data = transformed_df.to_dict('records')

            # Always show Distribution Comparison (Box/QQ tabs removed)
            fig = create_visualization(original_data, transformed_data,
                                       selected_cols, 'dist-tab', method)

            # Get statistics table
            stats_table = transformer.get_statistics_table(transformation_info)

            return fig, stats_table, transformed_data, original_data

        except Exception as e:
            fig = go.Figure()
            fig.update_layout(
                title=f"Error during transformation: {str(e)}",
                height=500
            )
            return fig, f"Error: {str(e)}", None, None

    # Default empty figure
    fig = go.Figure()
    fig.update_layout(
        title="Select columns and apply transformation to see results",
        height=500
    )
    return fig, "No transformation applied yet.", None, None


def create_visualization(original_data, transformed_data, columns, viz_type, method):
    """Create visualization based on selected type"""
    if not original_data or not transformed_data or not columns:
        fig = go.Figure()
        fig.update_layout(title="No data available for visualization", height=500)
        return fig

    # Convert stored data back to DataFrames
    orig_df = pd.DataFrame(original_data)
    trans_df = pd.DataFrame(transformed_data)

    palette = qualitative.Plotly
    color_map = {col: palette[i % len(palette)] for i, col in enumerate(columns)}

    if viz_type == 'dist-tab':
        # Distribution comparison
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Original Distribution', f'Transformed ({method}) Distribution'),
            vertical_spacing=0.15
        )

        for i, col in enumerate(columns[:5]):  # Limit to first 5 columns for clarity
            if col in orig_df.columns:
                # Original distribution
                fig.add_trace(
                    go.Histogram(
                        x=orig_df[col].dropna(),
                        name=f'Original {col}',
                        opacity=0.45,
                        nbinsx=50,
                        marker_color=color_map.get(col, 'blue'),
                        legendgroup=col,
                        showlegend=True
                    ),
                    row=1, col=1
                )

                # Transformed distribution
                if col in trans_df.columns:
                    fig.add_trace(
                        go.Histogram(
                            x=trans_df[col].dropna(),
                            name=f'Transformed {col}',
                            opacity=0.7,
                            nbinsx=50,
                            marker_color=color_map.get(col, 'red'),
                            legendgroup=col,
                            showlegend=True
                        ),
                        row=2, col=1
                    )

        fig.update_layout(
            height=600,
            showlegend=True,
            barmode='overlay',
            title_text=f"Distribution Comparison - {method} Transformation",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        fig.update_xaxes(title_text="Value", row=1, col=1)
        fig.update_xaxes(title_text="Transformed Value", row=2, col=1)
        fig.update_yaxes(title_text="Frequency", row=1, col=1)
        fig.update_yaxes(title_text="Frequency", row=2, col=1)

    elif viz_type == 'box-tab':
        # Box plot comparison
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Original Data', f'Transformed ({method})'),
            horizontal_spacing=0.15
        )

        # Limit to first 5 columns for readability
        display_cols = columns[:5]

        for i, col in enumerate(display_cols):
            if col in orig_df.columns:
                # Original box plot
                fig.add_trace(
                    go.Box(
                        y=orig_df[col].dropna(),
                        name=col,
                        marker_color=color_map.get(col, 'blue'),
                        boxpoints='outliers'
                    ),
                    row=1, col=1
                )

                # Transformed box plot
                if col in trans_df.columns:
                    fig.add_trace(
                        go.Box(
                            y=trans_df[col].dropna(),
                            name=col,
                            marker_color=color_map.get(col, 'red'),
                            boxpoints='outliers',
                            showlegend=False
                        ),
                        row=1, col=2
                    )

        fig.update_layout(
            height=500,
            title_text=f"Box Plot Comparison - {method} Transformation",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )

    elif viz_type == 'qq-tab':
        # QQ Plot for normality check
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Original QQ Plot', f'Transformed ({method}) QQ Plot'),
            horizontal_spacing=0.15
        )

        # QQ plots for up to first 5 columns, each with its own color
        for col in columns[:5]:
            if col not in orig_df.columns:
                continue

            original_series = orig_df[col].dropna()
            if len(original_series) < 3:
                continue

            qq_original = stats.probplot(original_series, dist="norm")
            fig.add_trace(
                go.Scatter(
                    x=qq_original[0][0],
                    y=qq_original[0][1],
                    mode='markers',
                    name=f'Original {col}',
                    marker=dict(color=color_map.get(col, 'blue'), size=6, opacity=0.7),
                    legendgroup=col,
                    showlegend=True
                ),
                row=1, col=1
            )

            # Reference line (no legend entry)
            fig.add_trace(
                go.Scatter(
                    x=[qq_original[0][0][0], qq_original[0][0][-1]],
                    y=[qq_original[1][0] + qq_original[1][1] * qq_original[0][0][0],
                       qq_original[1][0] + qq_original[1][1] * qq_original[0][0][-1]],
                    mode='lines',
                    name=f'Original Fit {col}',
                    line=dict(color=color_map.get(col, 'blue'), width=2, dash='dash'),
                    legendgroup=col,
                    showlegend=False
                ),
                row=1, col=1
            )

            if col in trans_df.columns:
                transformed_series = trans_df[col].dropna()
                if len(transformed_series) < 3:
                    continue

                qq_transformed = stats.probplot(transformed_series, dist="norm")
                fig.add_trace(
                    go.Scatter(
                        x=qq_transformed[0][0],
                        y=qq_transformed[0][1],
                        mode='markers',
                        name=f'Transformed {col}',
                        marker=dict(color=color_map.get(col, 'red'), size=6, opacity=0.7),
                        legendgroup=col,
                        showlegend=True
                    ),
                    row=1, col=2
                )

                fig.add_trace(
                    go.Scatter(
                        x=[qq_transformed[0][0][0], qq_transformed[0][0][-1]],
                        y=[qq_transformed[1][0] + qq_transformed[1][1] * qq_transformed[0][0][0],
                           qq_transformed[1][0] + qq_transformed[1][1] * qq_transformed[0][0][-1]],
                        mode='lines',
                        name=f'Transformed Fit {col}',
                        line=dict(color=color_map.get(col, 'red'), width=2, dash='dash'),
                        legendgroup=col,
                        showlegend=False
                    ),
                    row=1, col=2
                )

        fig.update_layout(
            height=500,
            title_text=f"QQ Plot - {method} Transformation",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        fig.update_xaxes(title_text="Theoretical Quantiles", row=1, col=1)
        fig.update_xaxes(title_text="Theoretical Quantiles", row=1, col=2)
        fig.update_yaxes(title_text="Sample Quantiles", row=1, col=1)
        fig.update_yaxes(title_text="Sample Quantiles", row=1, col=2)

    else:
        fig = go.Figure()
        fig.update_layout(
            title="Select a visualization type",
            height=500
        )

    return fig


# Tab 4: Outlier Detection Callbacks

# Callback to show/hide method-specific controls
@app.callback(
    [Output('zscore-container', 'style'),
     Output('percentile-container', 'style')],
    [Input('outlier-method', 'value')]
)
def toggle_method_controls(method):
    if method == 'zscore':
        return {'display': 'block'}, {'display': 'none'}
    elif method == 'percentile':
        return {'display': 'none'}, {'display': 'block'}
    else:  # iqr
        return {'display': 'none'}, {'display': 'none'}


# Main callback for outlier detection and removal
@app.callback(
    [Output('original-boxplot', 'figure'),
     Output('cleaned-boxplot', 'figure'),
     Output('outlier-stats', 'children'),
     Output('outlier-table-container', 'children'),
     Output('original-outlier-data', 'data'),
     Output('cleaned-outlier-data', 'data'),
     Output('outlier-details', 'data')],
    [Input('detect-outliers', 'n_clicks'),
     Input('remove-outliers', 'n_clicks'),
     Input('reset-outliers', 'n_clicks'),
     Input('outlier-viz-tabs', 'value')],
    [State('outlier-columns', 'value'),
     State('outlier-method', 'value'),
     State('iqr-threshold', 'value'),
     State('zscore-threshold', 'value'),
     State('percentile-threshold', 'value'),
     State('original-outlier-data', 'data'),
     State('cleaned-outlier-data', 'data'),
     State('outlier-details', 'data')]
)
def handle_outlier_operations(detect_clicks, remove_clicks, reset_clicks, viz_tab,
                              selected_cols, method, iqr_threshold,
                              zscore_threshold, percentile_threshold,
                              original_store, cleaned_store, outlier_store):
    ctx = callback_context
    if not ctx.triggered:
        raise PreventUpdate

    button_id = ctx.triggered[0]['prop_id'].split('.')[0]

    # Create a new detector instance
    detector = OutlierDetector(data_loader.df.copy())

    if button_id == 'reset-outliers':
        # Reset everything
        detector.reset()
        fig1 = create_empty_figure("Select columns and detect outliers")
        fig2 = create_empty_figure("Outliers removed data will appear here")
        stats = html.Div("Reset complete. Select columns to start.", className="alert alert-info")
        table = html.Div("No outliers detected.", className="alert alert-info")
        return fig1, fig2, stats, table, None, None, None

    if not selected_cols:
        fig1 = create_empty_figure("Please select at least one column")
        fig2 = create_empty_figure("Select columns first")
        stats = html.Div("Please select columns to analyze.", className="alert alert-warning")
        table = html.Div("No columns selected.", className="alert alert-warning")
        return fig1, fig2, stats, table, no_update, no_update, no_update

    if button_id == 'detect-outliers':
        try:
            # Detect outliers based on selected method
            if method == 'iqr':
                outliers_info = detector.detect_outliers_iqr(selected_cols, iqr_threshold)
            elif method == 'zscore':
                outliers_info = detector.detect_outliers_zscore(selected_cols, zscore_threshold)
            elif method == 'percentile':
                outliers_info = detector.detect_outliers_percentile(
                    selected_cols, percentile_threshold[0], percentile_threshold[1]
                )
            else:
                raise ValueError(f"Unknown method: {method}")

            # Store original data
            original_data = data_loader.df[selected_cols].to_dict('records')

            # Create visualizations
            fig1 = create_outlier_visualization(
                data_loader.df[selected_cols], selected_cols, viz_tab, 'Original', outliers_info
            )
            fig2 = create_empty_figure("Click 'Remove Outliers' to see cleaned data")

            # Get statistics and table
            stats = detector.get_statistics_html(outliers_info)
            table = detector.get_outliers_table(outliers_info)

            # Store data
            outlier_details = {
                col: {k: v for k, v in info.items() if k not in ['outlier_indices', 'outlier_values']}
                for col, info in outliers_info.items()
            }

            return fig1, fig2, stats, table, original_data, None, outlier_details

        except Exception as e:
            fig1 = create_empty_figure(f"Error: {str(e)}")
            fig2 = create_empty_figure("Error occurred")
            stats = html.Div(f"Error during outlier detection: {str(e)}", className="alert alert-danger")
            table = html.Div("Error occurred.", className="alert alert-danger")
            return fig1, fig2, stats, table, no_update, no_update, no_update

    elif button_id == 'remove-outliers':
        try:
            # Remove outliers
            if method == 'iqr':
                cleaned_df, outliers_info = detector.remove_outliers(
                    selected_cols, 'iqr', iqr_multiplier=iqr_threshold
                )
            elif method == 'zscore':
                cleaned_df, outliers_info = detector.remove_outliers(
                    selected_cols, 'zscore', z_threshold=zscore_threshold
                )
            elif method == 'percentile':
                cleaned_df, outliers_info = detector.remove_outliers(
                    selected_cols, 'percentile',
                    lower_percentile=percentile_threshold[0],
                    upper_percentile=percentile_threshold[1]
                )
            else:
                raise ValueError(f"Unknown method: {method}")

            # Get original data if not stored
            if not original_store:
                original_data = data_loader.df[selected_cols].to_dict('records')
            else:
                original_data = original_store

            # Store cleaned data
            cleaned_data = cleaned_df[selected_cols].to_dict('records')

            # Create visualizations
            fig1 = create_outlier_visualization(
                data_loader.df[selected_cols], selected_cols, viz_tab, 'Original', outliers_info
            )
            fig2 = create_outlier_visualization(
                cleaned_df[selected_cols], selected_cols, viz_tab, 'Cleaned', None
            )

            # Get statistics and table
            stats = detector.get_statistics_html(outliers_info)
            table = detector.get_outliers_table(outliers_info)

            # Store outlier details
            outlier_details = {
                col: {k: v for k, v in info.items() if k not in ['outlier_indices', 'outlier_values']}
                for col, info in outliers_info.items()
            }

            return fig1, fig2, stats, table, original_data, cleaned_data, outlier_details

        except Exception as e:
            fig1 = create_empty_figure(f"Error: {str(e)}")
            fig2 = create_empty_figure("Error occurred")
            stats = html.Div(f"Error during outlier removal: {str(e)}", className="alert alert-danger")
            table = html.Div("Error occurred.", className="alert alert-danger")
            return fig1, fig2, stats, table, no_update, no_update, no_update

    elif button_id == 'outlier-viz-tabs' and (original_store or cleaned_store):
        # Switching visualization tabs with existing data
        try:
            # Recreate visualizations with stored data
            if original_store:
                orig_df = pd.DataFrame(original_store)
                fig1 = create_outlier_visualization(
                    orig_df, selected_cols, viz_tab, 'Original',
                    outlier_store if outlier_store else None
                )
            else:
                fig1 = create_empty_figure("No original data available")

            if cleaned_store:
                cleaned_df = pd.DataFrame(cleaned_store)
                fig2 = create_outlier_visualization(
                    cleaned_df, selected_cols, viz_tab, 'Cleaned', None
                )
            else:
                fig2 = create_empty_figure("No cleaned data available")

            return fig1, fig2, no_update, no_update, no_update, no_update, no_update

        except Exception as e:
            fig1 = create_empty_figure(f"Error: {str(e)}")
            fig2 = create_empty_figure("Error occurred")
            return fig1, fig2, no_update, no_update, no_update, no_update, no_update

    # Default empty figures
    fig1 = create_empty_figure("Select columns and detect outliers")
    fig2 = create_empty_figure("Outliers removed data will appear here")
    stats = html.Div("No outliers detected yet.", className="alert alert-info")
    table = html.Div("No outliers detected.", className="alert alert-info")
    return fig1, fig2, stats, table, None, None, None


def create_empty_figure(title):
    """Create an empty figure with a message"""
    fig = go.Figure()
    fig.update_layout(
        title=title,
        height=500,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig


def create_outlier_visualization(df, columns, viz_type, title_prefix, outliers_info):
    """Create visualization for outlier detection results"""

    if viz_type == 'boxplot-tab':
        # Create box plot
        fig = go.Figure()

        for col in columns[:10]:  # Limit to 10 columns for readability
            if col in df.columns:
                fig.add_trace(go.Box(
                    y=df[col].dropna(),
                    name=col,
                    boxpoints=False,
                    marker_color='blue' if title_prefix == 'Original' else 'green'
                ))

        fig.update_layout(
            title=f"{title_prefix} Data - Box Plot",
            height=500,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=True
        )
        fig.update_yaxes(title_text="Value")

        # Add outlier bounds if available
        if outliers_info and title_prefix == 'Original':
            for col, info in outliers_info.items():
                if col in df.columns:
                    lower = info.get('lower_bound', None)
                    upper = info.get('upper_bound', None)

                    if lower is not None and pd.notnull(lower):
                        fig.add_hline(
                            y=lower,
                            line_dash="dash",
                            line_color="red",
                            opacity=0.5,
                            annotation_text=f"Lower Bound ({col})"
                        )

                    if upper is not None and pd.notnull(upper):
                        fig.add_hline(
                            y=upper,
                            line_dash="dash",
                            line_color="red",
                            opacity=0.5,
                            annotation_text=f"Upper Bound ({col})"
                        )

        return fig

    elif viz_type == 'distribution-tab':
        # Create distribution comparison
        fig = make_subplots(
            rows=len(columns[:3]), cols=1,
            subplot_titles=[f"{col}" for col in columns[:3]],
            vertical_spacing=0.1
        )

        for i, col in enumerate(columns[:3]):
            if col in df.columns:
                fig.add_trace(
                    go.Histogram(
                        x=df[col].dropna(),
                        name=col,
                        nbinsx=50,
                        marker_color='blue' if title_prefix == 'Original' else 'green',
                        opacity=0.7
                    ),
                    row=i + 1, col=1
                )

                # Add mean line
                mean_val = df[col].mean()
                fig.add_vline(
                    x=mean_val,
                    line_dash="dash",
                    line_color="red",
                    row=i + 1, col=1,
                    annotation_text=f"Mean: {mean_val:.2f}"
                )

        fig.update_layout(
            title=f"{title_prefix} Data - Distribution",
            height=800,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=False
        )

        return fig

    # Default box plot
    return create_outlier_visualization(df, columns, 'boxplot-tab', title_prefix, outliers_info)


# Tab 5: Dimensionality Reduction Callbacks

# Callback to show/hide outlier threshold
@app.callback(
    Output('outlier-threshold-container', 'style'),
    [Input('preprocessing-options', 'value')]
)
def toggle_outlier_threshold(options):
    if 'remove_outliers' in options:
        return {'display': 'block'}
    return {'display': 'none'}


# Main callback for PCA analysis
@app.callback(
    [Output('pca-plot', 'figure'),
     Output('variance-summary', 'children'),
     Output('pca-components-table', 'children'),
     Output('pca-results-store', 'data')],
    [Input('run-pca', 'n_clicks'),
     Input('reset-pca', 'n_clicks'),
     Input('pca-viz-tabs', 'value')],
    [State('pca-columns', 'value'),
     State('n-components', 'value'),
     State('preprocessing-options', 'value'),
     State('outlier-threshold', 'value'),
     State('pca-results-store', 'data')]
)
def handle_pca_analysis(run_clicks, reset_clicks, viz_tab,
                        selected_cols, n_components, preprocessing_options,
                        outlier_threshold, pca_store):
    ctx = callback_context
    if not ctx.triggered:
        raise PreventUpdate

    button_id = ctx.triggered[0]['prop_id'].split('.')[0]

    # Create a new PCA analyzer instance
    analyzer = PCAAnalyzer(data_loader.df.copy())

    if button_id == 'reset-pca':
        # Reset everything
        analyzer.reset()
        fig = create_empty_pca_figure("Select columns and run PCA")
        summary = html.Div("Reset complete. Select columns to start PCA analysis.",
                           className="alert alert-info")
        table = html.Div("No PCA results available.", className="alert alert-info")
        return fig, summary, table, None

    if not selected_cols or len(selected_cols) < 2:
        fig = create_empty_pca_figure("Please select at least 2 columns")
        summary = html.Div("Please select at least 2 numerical features for PCA.",
                           className="alert alert-warning")
        table = html.Div("No features selected.", className="alert alert-warning")
        return fig, summary, table, no_update

    if button_id == 'run-pca':
        try:
            # Prepare preprocessing options
            normalize = 'normalize' in preprocessing_options
            handle_missing = 'handle_missing' in preprocessing_options
            remove_outliers = 'remove_outliers' in preprocessing_options

            # Run PCA
            pca_results = analyzer.perform_pca(
                columns=selected_cols,
                n_components=n_components,
                normalize=normalize,
                handle_missing=handle_missing,
                remove_outliers=remove_outliers,
                outlier_threshold=outlier_threshold
            )

            if pca_results is None:
                fig = create_empty_pca_figure("Error in PCA calculation")
                summary = html.Div("Error occurred during PCA calculation. Check your data.",
                                   className="alert alert-danger")
                table = html.Div("Error occurred.", className="alert alert-danger")
                return fig, summary, table, None

            # Create visualization based on selected tab
            if viz_tab == 'scatter-tab':
                fig = analyzer.create_scatter_plot()
            elif viz_tab == 'biplot-tab':
                fig = analyzer.create_biplot()
            elif viz_tab == 'scree-tab':
                fig = analyzer.create_scree_plot()
            elif viz_tab == 'loadings-tab':
                fig = analyzer.create_loadings_plot()
            else:
                fig = analyzer.create_scatter_plot()

            # Get variance summary and components table
            summary = analyzer.get_variance_summary_html()
            table = analyzer.get_components_table()

            # Store PCA results (simplified for storage)
            pca_store_data = {
                'selected_cols': selected_cols,
                'n_components': n_components,
                'explained_variance': pca_results['explained_variance'].tolist(),
                'total_variance': pca_results['total_variance_explained'],
                'preprocessing_options': preprocessing_options,
                # Store the actual PCA results to avoid re-computation
                'pca_data': pca_results['pca_data'].to_dict('records') if 'pca_data' in pca_results else None,
                'loadings': pca_results['loadings'].tolist() if 'loadings' in pca_results else None,
                'components': pca_results['components'].tolist() if 'components' in pca_results else None
            }

            return fig, summary, table, pca_store_data

        except Exception as e:
            fig = create_empty_pca_figure(f"Error: {str(e)}")
            summary = html.Div(f"Error during PCA: {str(e)}", className="alert alert-danger")
            table = html.Div("Error occurred.", className="alert alert-danger")
            return fig, summary, table, None

    elif button_id == 'pca-viz-tabs' and pca_store:
        # Switching visualization tabs with existing PCA results - NO RECOMPUTATION
        try:
            # Restore PCA results from stored data to avoid expensive re-computation
            if not analyzer.restore_pca_results(pca_store):
                # If restore fails, show error
                fig = create_empty_pca_figure("Error restoring PCA results. Please run PCA again.")
                return fig, no_update, no_update, no_update
            
            # Get stored visualization tab
            viz_tab = callback_context.triggered[0]['prop_id'].split('.')[0]
            if 'pca-viz-tabs' in viz_tab:
                viz_tab = callback_context.states['pca-viz-tabs.value']
            
            # Create visualization based on selected tab using stored results
            if viz_tab == 'scatter-tab':
                fig = analyzer.create_scatter_plot()
            elif viz_tab == 'biplot-tab':
                fig = analyzer.create_biplot()
            elif viz_tab == 'scree-tab':
                fig = analyzer.create_scree_plot()
            elif viz_tab == 'loadings-tab':
                fig = analyzer.create_loadings_plot()
            else:
                fig = analyzer.create_scatter_plot()

            return fig, no_update, no_update, no_update

        except Exception as e:
            fig = create_empty_pca_figure(f"Error switching visualization: {str(e)}")
            return fig, no_update, no_update, no_update

    # Default empty figure
    fig = create_empty_pca_figure("Select columns and run PCA")
    summary = html.Div("No PCA results yet. Click 'Run PCA Analysis' to start.",
                       className="alert alert-info")
    table = html.Div("No PCA components available.", className="alert alert-info")
    return fig, summary, table, None


def create_empty_pca_figure(title):
    """Create an empty figure with a message"""
    fig = go.Figure()
    fig.update_layout(
        title=title,
        height=500,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig


# Tab 6: Normality Analysis Callbacks

# Callback to show/hide outlier threshold
@app.callback(
    Output('normality-outlier-container', 'style'),
    [Input('normality-preprocessing', 'value')]
)
def toggle_normality_outlier_threshold(options):
    if 'remove_outliers' in options:
        return {'display': 'block'}
    return {'display': 'none'}


# Main callback for normality analysis
@app.callback(
    [Output('normality-plots-container', 'children'),
     Output('normality-plots-container', 'className'),
     Output('normality-results-container', 'children'),
     Output('normality-results-container', 'className')],
    [Input('run-normality', 'n_clicks'),
     Input('reset-normality', 'n_clicks')],
    [State('normality-column', 'value'),
     State('normality-tests', 'value'),
     State('normality-preprocessing', 'value'),
     State('normality-iqr-threshold', 'value')]
    ,
    prevent_initial_call=True
)
def handle_normality_analysis(run_clicks, reset_clicks,
                              selected_col, tests, preprocessing_options,
                              iqr_threshold):
    import time
    start_time = time.time()
    
    ctx = callback_context
    if not ctx.triggered:
        raise PreventUpdate

    button_id = ctx.triggered[0]['prop_id'].split('.')[0]

    # Quick timeout check - don't let it run more than 10 seconds
    if time.time() - start_time > 10:
        msg = "Analysis timed out. Try with a smaller dataset or fewer preprocessing steps."
        return msg, "alert alert-warning", msg, "alert alert-warning"

    # Create a new analyzer instance with just the selected column
    analyzer = NormalityAnalyzer(data_loader.df[selected_col].copy())

    if button_id == 'reset-normality':
        # Reset everything
        analyzer.reset()
        plots = "Click 'Run Normality Analysis' to generate plots."
        results = "Click 'Run Normality Analysis' to generate results."
        return plots, "alert alert-info", results, "alert alert-info"

    if not selected_col:
        msg = "Please select a numerical column for analysis."
        return msg, "alert alert-warning", msg, "alert alert-warning"

    if button_id == 'run-normality':
        # Show CSS-based loading spinner
        loading_spinner = html.Div([
            html.Div([
                html.Div(
                    style={
                        'width': '60px',
                        'height': '60px',
                        'border': '4px solid #f3f3f3',
                        'borderTop': '4px solid #ff6f00',
                        'borderRadius': '50%',
                        'animation': 'spin 2s linear infinite',
                        'marginBottom': '1rem'
                    }
                ),
                html.Div("Running normality analysis...", 
                        style={
                            'color': '#1a237e',
                            'fontSize': '0.9rem',
                            'textAlign': 'center',
                            'fontFamily': 'Segoe UI, Tahoma, Geneva, Verdana, sans-serif'
                        })
            ], style={
                'display': 'flex',
                'flexDirection': 'column',
                'justifyContent': 'center',
                'alignItems': 'center',
                'padding': '2rem',
                'minHeight': '200px'
            })
        ], style={
            'display': 'flex',
            'justifyContent': 'center',
            'alignItems': 'center'
        })
        
        # Add CSS for animation
        loading_with_css = html.Div([
            html.Div("""
                <style>
                    @keyframes spin {
                        0% { transform: rotate(0deg); }
                        100% { transform: rotate(360deg); }
                    }
                </style>
            """, style={'display': 'none'}),
            loading_spinner
        ])
        
        # Timeout check before starting heavy processing
        if time.time() - start_time > 5:
            msg = "Analysis taking too long to start. Try refreshing the page."
            return msg, "alert alert-warning", msg, "alert alert-warning"
            
        try:
            # Prepare preprocessing options
            remove_missing = 'remove_missing' in preprocessing_options
            remove_outliers = 'remove_outliers' in preprocessing_options
            log_transform = 'log_transform' in preprocessing_options
            boxcox_transform = 'boxcox_transform' in preprocessing_options

            # Note: Only one transformation can be applied at a time
            if log_transform and boxcox_transform:
                # If both selected, prioritize log transform
                boxcox_transform = False

            # Preprocess data
            if time.time() - start_time > 7:
                msg = "Analysis timeout during preprocessing. Try fewer preprocessing steps."
                return msg, "alert alert-warning", msg, "alert alert-warning"
                
            processed_data, original_data = analyzer.preprocess_data(
                remove_missing=remove_missing,
                remove_outliers=remove_outliers,
                iqr_threshold=iqr_threshold,
                log_transform=log_transform,
                boxcox_transform=boxcox_transform
            )

            if processed_data is None or len(processed_data) < 3:
                msg = "Not enough data available after preprocessing. Try different options."
                return msg, "alert alert-warning", msg, "alert alert-warning"

            # Run normality tests
            if time.time() - start_time > 8:
                msg = "Analysis timeout during tests. Try a simpler test."
                return msg, "alert alert-warning", msg, "alert alert-warning"
                
            selected_tests = [tests] if isinstance(tests, str) and tests else (tests or [])
            test_results = analyzer.run_normality_tests(processed_data, selected_tests)

            # Get descriptive statistics
            desc_stats = analyzer.get_descriptive_stats(processed_data, original_data)

            # Create visualizations with timeout protection
            if time.time() - start_time > 9:
                msg = "Analysis timeout during plot generation. Results are shown below."
                # Return results without plots
                results_table = analyzer.get_normality_results_html(test_results)
                results = html.Div([results_table])
                return msg, "alert alert-warning", results, ""
                
            fig1 = analyzer.create_histogram_plot(processed_data, selected_col)
            fig2 = analyzer.create_qq_plot(processed_data, selected_col)

            # Get statistics tables
            stats_table = analyzer.get_descriptive_stats_html(desc_stats)
            results_table = analyzer.get_normality_results_html(test_results)

            plots = html.Div([
                html.Div([
                    html.Div([
                        html.H6("Histogram with Normal Distribution", className="mb-2 text-primary"),
                        dcc.Graph(id='normality-histogram', figure=fig1, config={'displayModeBar': True}),
                    ], className="col-lg-6"),
                    html.Div([
                        html.H6("Q-Q Plot", className="mb-2 text-primary"),
                        dcc.Graph(id='normality-qqplot', figure=fig2, config={'displayModeBar': True}),
                    ], className="col-lg-6"),
                ], className="row g-3")
            ])

            results = html.Div([
                html.Div([
                    html.Div([
                        html.H6("Descriptive Statistics", className="mb-3 text-primary"),
                        stats_table,
                    ], className="col-lg-6"),
                    html.Div([
                        html.H6("Normality Test Results", className="mb-3 text-primary"),
                        results_table,
                    ], className="col-lg-6"),
                ], className="row g-3")
            ])

            return plots, "", results, ""

        except Exception as e:
            msg = f"Error during normality analysis: {str(e)}"
            return msg, "alert alert-danger", msg, "alert alert-danger"

    plots = "Click 'Run Normality Analysis' to generate plots."
    results = "Click 'Run Normality Analysis' to generate results."
    return plots, "alert alert-info", results, "alert alert-info"


def create_empty_normality_figure(title):
    """Create an empty figure with a message"""
    fig = go.Figure()
    fig.update_layout(
        title=title,
        height=400,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig


# Tab 7: Geographic Visualization Callbacks

# Callback to update time slider range
@app.callback(
    [Output('time-slider', 'max'),
     Output('time-slider', 'marks'),
     Output('time-slider', 'disabled'),
     Output('total-time', 'children')],
    [Input('time-frames-store', 'data')]
)
def update_time_slider(frames_data):
    if frames_data and 'frames' in frames_data:
        n_frames = len(frames_data['frames'])
        marks = {i: '' for i in range(0, n_frames, max(1, n_frames // 10))}
        return n_frames - 1, marks, False, str(n_frames)
    return 100, None, True, "100"


# Main callback for map generation and animation
@app.callback(
    [Output('us-map', 'figure'),
     Output('map-statistics', 'children'),
     Output('city-details-table', 'children'),
     Output('map-data-store', 'data'),
     Output('time-frames-store', 'data'),
     Output('current-time', 'children'),
     Output('time-slider', 'value'),
     Output('animation-state', 'data')],
    [Input('generate-map', 'n_clicks'),
     Input('start-animation', 'n_clicks'),
     Input('pause-animation', 'n_clicks'),
     Input('reset-map', 'n_clicks'),
     Input('time-slider', 'value'),
     Input('animation-interval', 'n_intervals'),
     Input('rewind-btn', 'n_clicks'),
     Input('backward-btn', 'n_clicks'),
     Input('play-pause-btn', 'n_clicks'),
     Input('forward-btn', 'n_clicks'),
     Input('fast-forward-btn', 'n_clicks')],
    [State('map-data-store', 'data'),
     State('time-frames-store', 'data'),
     State('animation-state', 'data'),
     State('animation-speed', 'value')]
)
def handle_geographic_visualization(generate_clicks, start_clicks, pause_clicks, reset_clicks,
                                    slider_value, interval_n, rewind_clicks, backward_clicks,
                                    play_pause_clicks, forward_clicks, fast_forward_clicks,
                                    map_store, frames_store, anim_state, anim_speed):
    ctx = callback_context
    if not ctx.triggered:
        raise PreventUpdate

    button_id = ctx.triggered[0]['prop_id'].split('.')[0]

    # Create analyzer instance
    analyzer = GeographicAnalyzer(data_loader.df.copy())

    # Fixed map configuration for Tab 7
    map_type = 'bubble'
    bubble_scale = 1
    show_names = True

    # Prefer city-level columns if available
    if 'ORIGIN_CITY' in analyzer.df.columns:
        location_col = 'ORIGIN_CITY'
    elif 'DEST_CITY' in analyzer.df.columns:
        location_col = 'DEST_CITY'
    else:
        location_col = 'ORIGIN'

    # Animation state management
    current_state = anim_state or {'playing': False, 'current_frame': 0}
    current_frame = current_state.get('current_frame', 0)
    is_playing = current_state.get('playing', False)

    if button_id == 'reset-map':
        # Reset everything
        analyzer.reset()
        fig = create_empty_map_figure("Select data columns to visualize on map")
        stats = html.Div("Reset complete. Configure map settings and generate.",
                         className="alert alert-info")
        table = html.Div("No city data available.", className="alert alert-info")
        return fig, stats, table, None, None, "0", 0, {'playing': False, 'current_frame': 0}

    if button_id == 'generate-map':
        try:
            geo_data, frames = analyzer.extract_yearly_arr_dep_by_location(
                location_column=location_col,
                date_column='FL_DATE',
                arr_delay_col='ARR_DELAY',
                dep_delay_col='DEP_DELAY',
                top_n=150,
                time_granularity='quarter'
            )

            if geo_data is None or len(geo_data) == 0:
                fig = create_empty_map_figure("No valid geographic data found")
                stats = html.Div("Could not extract geographic data. Check column selection.",
                                 className="alert alert-warning")
                table = html.Div("No valid data.", className="alert alert-warning")
                return fig, stats, table, None, None, "0", 0, {'playing': False, 'current_frame': 0}

            log_scale = False

            if frames:
                # Use first frame for initial display
                arr_mean_col = 'ARR_DELAY_mean' if 'ARR_DELAY_mean' in geo_data.columns else None
                dep_mean_col = 'DEP_DELAY_mean' if 'DEP_DELAY_mean' in geo_data.columns else None

                global_scale = {}
                if arr_mean_col:
                    global_scale['arr_min'] = float(pd.to_numeric(geo_data[arr_mean_col], errors='coerce').min())
                    global_scale['arr_max'] = float(pd.to_numeric(geo_data[arr_mean_col], errors='coerce').max())
                if dep_mean_col:
                    global_scale['dep_max_abs'] = float(pd.to_numeric(geo_data[dep_mean_col], errors='coerce').abs().max())

                frames_data = {
                    'frames': [
                        {
                            'date': str(frame.get('date')),
                            'data': frame.get('data').to_dict('records') if hasattr(frame.get('data'), 'to_dict') else frame.get('data'),
                            'stats': frame.get('stats')
                        }
                        for frame in frames
                    ],
                    'total_frames': len(frames),
                    'scale': global_scale
                }
                fig = analyzer.create_animated_map(
                    frames, 0, map_type, bubble_scale, show_names, scale=global_scale
                )
                current_frame = 0
            else:
                # Static map
                fig = analyzer.create_static_map(
                    geo_data, map_type, bubble_scale, show_names, log_scale
                )
                frames_data = None

            # Get statistics and table
            stats = analyzer.get_map_statistics(geo_data, analyzer.animation_frames)
            table = analyzer.get_city_details_table(geo_data)

            # Store data
            map_store_data = {
                'geo_data': geo_data.to_dict('records'),
                'columns': list(geo_data.columns),
                'location_col': location_col,
                'delay_metric': 'ARR_DELAY'
            }

            return fig, stats, table, map_store_data, frames_data, "1", 0, {'playing': False, 'current_frame': 0}

        except Exception as e:
            fig = create_empty_map_figure(f"Error: {str(e)}")
            stats = html.Div(f"Error generating map: {str(e)}", className="alert alert-danger")
            table = html.Div("Error occurred.", className="alert alert-danger")
            return fig, stats, table, None, None, "0", 0, {'playing': False, 'current_frame': 0}

    # Animation control buttons
    elif button_id == 'start-animation':
        if frames_store and 'frames' in frames_store:
            return no_update, no_update, no_update, no_update, no_update, no_update, no_update, {'playing': True,
                                                                                                 'current_frame': current_frame}

    elif button_id == 'pause-animation':
        return no_update, no_update, no_update, no_update, no_update, no_update, no_update, {'playing': False,
                                                                                             'current_frame': current_frame}

    elif button_id == 'play-pause-btn':
        if frames_store and 'frames' in frames_store:
            new_state = not is_playing
            return no_update, no_update, no_update, no_update, no_update, no_update, no_update, {'playing': new_state,
                                                                                                 'current_frame': current_frame}

    elif button_id == 'rewind-btn':
        if frames_store and 'frames' in frames_store:
            new_frame = 0
            fig = update_animation_frame(analyzer, frames_store, new_frame, map_type, bubble_scale)
            current_label = str(frames_store['frames'][new_frame].get('date', new_frame + 1))
            return fig, no_update, no_update, no_update, no_update, current_label, new_frame, {'playing': False,
                                                                                                    'current_frame': new_frame}

    elif button_id == 'backward-btn':
        if frames_store and 'frames' in frames_store and current_frame > 0:
            new_frame = max(0, current_frame - 1)
            fig = update_animation_frame(analyzer, frames_store, new_frame, map_type, bubble_scale)
            current_label = str(frames_store['frames'][new_frame].get('date', new_frame + 1))
            return fig, no_update, no_update, no_update, no_update, current_label, new_frame, {'playing': False,
                                                                                                    'current_frame': new_frame}

    elif button_id == 'forward-btn':
        if frames_store and 'frames' in frames_store:
            max_frame = len(frames_store['frames']) - 1
            new_frame = min(max_frame, current_frame + 1)
            fig = update_animation_frame(analyzer, frames_store, new_frame, map_type, bubble_scale)
            current_label = str(frames_store['frames'][new_frame].get('date', new_frame + 1))
            return fig, no_update, no_update, no_update, no_update, current_label, new_frame, {'playing': False,
                                                                                                    'current_frame': new_frame}

    elif button_id == 'fast-forward-btn':
        if frames_store and 'frames' in frames_store:
            new_frame = len(frames_store['frames']) - 1
            fig = update_animation_frame(analyzer, frames_store, new_frame, map_type, bubble_scale)
            current_label = str(frames_store['frames'][new_frame].get('date', new_frame + 1))
            return fig, no_update, no_update, no_update, no_update, current_label, new_frame, {'playing': False,
                                                                                                    'current_frame': new_frame}

    elif button_id == 'time-slider':
        if frames_store and 'frames' in frames_store:
            new_frame = slider_value
            fig = update_animation_frame(analyzer, frames_store, new_frame, map_type, bubble_scale)
            current_label = str(frames_store['frames'][new_frame].get('date', new_frame + 1))
            return fig, no_update, no_update, no_update, no_update, current_label, new_frame, {'playing': False,
                                                                                                    'current_frame': new_frame}

    elif button_id == 'animation-interval' and is_playing:
        if frames_store and 'frames' in frames_store:
            max_frame = len(frames_store['frames']) - 1
            new_frame = (current_frame + 1) % (max_frame + 1)

            # Adjust speed based on anim_speed
            if anim_speed > 1:
                # Faster animation - skip frames
                new_frame = min(max_frame, current_frame + int(anim_speed))
            elif anim_speed < 1:
                # Slower animation - only advance every few intervals
                if interval_n % int(1 / anim_speed) == 0:
                    new_frame = (current_frame + 1) % (max_frame + 1)
                else:
                    new_frame = current_frame

            fig = update_animation_frame(analyzer, frames_store, new_frame, map_type, bubble_scale)
            current_label = str(frames_store['frames'][new_frame].get('date', new_frame + 1))
            return fig, no_update, no_update, no_update, no_update, current_label, new_frame, {'playing': True,
                                                                                                    'current_frame': new_frame}

    # Default return
    fig = create_empty_map_figure("Configure and generate map")
    stats = html.Div("No map generated yet.", className="alert alert-info")
    table = html.Div("No city data available.", className="alert alert-info")
    return fig, stats, table, no_update, no_update, "0", 0, {'playing': False, 'current_frame': 0}


def create_empty_map_figure(title):
    """Create an empty map figure with a message"""
    fig = go.Figure()
    fig.update_layout(
        title=title,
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
    return fig


def update_animation_frame(analyzer, frames_store, frame_index, map_type, bubble_scale):
    """Update animation frame"""
    if not frames_store or 'frames' not in frames_store:
        return create_empty_map_figure("No animation data")

    frames = frames_store['frames']
    scale = frames_store.get('scale') if isinstance(frames_store, dict) else None
    if frame_index >= len(frames):
        return create_empty_map_figure("Invalid frame index")

    show_names = True  # Default
    return analyzer.create_animated_map(frames, frame_index, map_type, bubble_scale, show_names, scale=scale)


# Callback to control animation interval
@app.callback(
    Output('animation-interval', 'disabled'),
    [Input('animation-state', 'data')]
)
def control_animation_interval(anim_state):
    if anim_state and anim_state.get('playing', False):
        return False
    return True


if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)