# assets/header_component.py
import dash
from dash import html, dcc


def create_header():
    """Create a consistent header for all tabs"""
    return html.Header([
        html.Div([
            html.Div([
                html.H1([
                    html.I(className="fas fa-plane-departure me-3"),
                    "Flight Delay Intelligence Dashboard"
                ], className="display-4 fw-bold mb-3"),
            ], className="container text-center py-5"),
        ], className="bg-gradient-primary text-white rounded-bottom-4 shadow-lg"),
    ], className="app-header")