# components/layout.py - CORRECTED VERSION
import dash
from dash import html, dcc
from assets.header_component import create_header
from .tab1_loader import create_tab1_content
from .tab2_cleaner import create_tab2_content
from .tab3_transformer import create_tab3_content
from .tab4_outlier import create_tab4_content
from .tab5_dimreduction import create_tab5_content
from .tab6_normality import create_tab6_content
from .tab7_geographic import create_tab7_content


def create_layout(data_loader, data_cleaner):
    """Create the main application layout with new styling"""

    return html.Div([
        # Header Section
        create_header(),

        # Sticky top tabs bar
        html.Div([
            dcc.Tabs(
                id="tabs",
                value='tab-1',
                children=[
                    dcc.Tab(
                        label='📥 Data Loading',
                        value='tab-1',
                        className='custom-tab',
                        selected_className='custom-tab--selected'
                    ),
                    dcc.Tab(
                        label='🧹 Data Cleaning',
                        value='tab-2',
                        className='custom-tab',
                        selected_className='custom-tab--selected'
                    ),
                    dcc.Tab(
                        label='🔄 Transformation',
                        value='tab-3',
                        className='custom-tab',
                        selected_className='custom-tab--selected'
                    ),
                    dcc.Tab(
                        label='📊 Outlier Detection',
                        value='tab-4',
                        className='custom-tab',
                        selected_className='custom-tab--selected'
                    ),
                    dcc.Tab(
                        label='📉 Dimensionality',
                        value='tab-5',
                        className='custom-tab',
                        selected_className='custom-tab--selected'
                    ),
                    dcc.Tab(
                        label='📈 Normality',
                        value='tab-6',
                        className='custom-tab',
                        selected_className='custom-tab--selected'
                    ),
                    dcc.Tab(
                        label='🗺️ Geographic',
                        value='tab-7',
                        className='custom-tab',
                        selected_className='custom-tab--selected'
                    ),
                ],
                className="custom-tabs"
            ),
        ], className="app-top-tabs"),

        # Main content with left sidebar navigation
        html.Main([
            html.Div([
                html.Aside([
                    html.Div(
                        id='sidebar-extra',
                        className="app-sidebar-extra"
                    ),
                ], className="app-sidebar"),

                html.Section([
                    html.Div(
                        id='tabs-content',
                        className="container-fluid fade-in"
                    ),
                ], className="app-content"),
            ], className="app-shell"),
        ], className="py-4"),

        # Footer
        html.Footer([
            html.Div([
                html.P("Made by Dhatrija Sukasi", className="text-center text-white mb-0")
            ], className="container py-3"),
        ], className="bg-primary text-white mt-5 rounded-top-4"),

        # Hidden stores
        dcc.Store(id='cleaned-data-store'),
    ], className="dash-app-container")