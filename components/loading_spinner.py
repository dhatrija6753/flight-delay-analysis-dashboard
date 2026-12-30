"""Flight SVG loading spinner component"""

from dash import html


def create_flight_spinner(size="medium", text="Loading..."):
    """Create a flight-themed loading spinner"""
    
    size_map = {
        "small": {"width": "40px", "height": "40px"},
        "medium": {"width": "60px", "height": "60px"},
        "large": {"width": "80px", "height": "80px"}
    }
    
    spinner_size = size_map.get(size, size_map["medium"])
    
    return html.Div([
        # Flight SVG with animation
        html.Div([
            html.Svg(
                html.G([
                    # Airplane body
                    html.Path(
                        d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z",
                        fill="none",
                        stroke="#ff6f00",
                        strokeWidth="2"
                    ),
                    # Simplified airplane shape
                    html.Path(
                        d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z",
                        fill="#1a237e",
                        stroke="#ff6f00",
                        strokeWidth="1"
                    )
                ]),
                width=spinner_size["width"],
                height=spinner_size["height"],
                viewBox="0 0 24 24",
                style={
                    'animation': 'fly 2s ease-in-out infinite',
                    'transformOrigin': 'center'
                }
            )
        ], style={
            'display': 'flex',
            'justifyContent': 'center',
            'alignItems': 'center',
            'marginBottom': '1rem'
        }),
        
        # Loading text
        html.Div(
            text,
            style={
                'color': '#1a237e',
                'fontSize': '0.9rem',
                'textAlign': 'center',
                'fontFamily': 'Segoe UI, Tahoma, Geneva, Verdana, sans-serif'
            }
        )
    ], style={
        'display': 'flex',
        'flexDirection': 'column',
        'justifyContent': 'center',
        'alignItems': 'center',
        'padding': '2rem',
        'minHeight': '200px'
    })


def get_flight_spinner_css():
    """CSS for flight spinner animation"""
    return """
    @keyframes fly {
        0% {
            transform: translateY(0px) rotate(0deg);
            opacity: 1;
        }
        25% {
            transform: translateY(-10px) rotate(-5deg);
            opacity: 0.8;
        }
        50% {
            transform: translateY(-20px) rotate(0deg);
            opacity: 1;
        }
        75% {
            transform: translateY(-10px) rotate(5deg);
            opacity: 0.8;
        }
        100% {
            transform: translateY(0px) rotate(0deg);
            opacity: 1;
        }
    }
    
    @keyframes pulse {
        0%, 100% {
            opacity: 1;
        }
        50% {
            opacity: 0.5;
        }
    }
    
    .flight-spinner-container {
        background: rgba(26, 35, 126, 0.05);
        border: 1px solid rgba(26, 35, 126, 0.1);
        border-radius: 8px;
        backdrop-filter: blur(10px);
    }
    
    .loading-overlay {
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(255, 255, 255, 0.9);
        display: flex;
        justify-content: center;
        align-items: center;
        z-index: 1000;
        border-radius: 8px;
    }
    """


def create_loading_overlay(component_id, size="medium", text="Processing..."):
    """Create a loading overlay that can be shown/hidden"""
    return html.Div(
        id=component_id,
        children=[
            html.Div([
                create_flight_spinner(size, text)
            ], className="loading-overlay")
        ],
        style={
            'position': 'relative',
            'minHeight': '200px'
        }
    )


def create_simple_flight_spinner():
    """Simple inline flight spinner"""
    return html.Span([
        html.Svg(
            html.Path(
                d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z",
                fill="#ff6f00",
                style={'animation': 'spin 2s linear infinite'}
            ),
            width="20px",
            height="20px",
            viewBox="0 0 24 24",
            style={'marginRight': '8px', 'verticalAlign': 'middle'}
        ),
        "Loading..."
    ], style={
        'display': 'inline-flex',
        'alignItems': 'center',
        'color': '#1a237e',
        'fontSize': '0.9rem'
    })


def get_extended_spinner_css():
    """Extended CSS including spin animation"""
    return """
    @keyframes fly {
        0% {
            transform: translateY(0px) rotate(0deg);
            opacity: 1;
        }
        25% {
            transform: translateY(-10px) rotate(-5deg);
            opacity: 0.8;
        }
        50% {
            transform: translateY(-20px) rotate(0deg);
            opacity: 1;
        }
        75% {
            transform: translateY(-10px) rotate(5deg);
            opacity: 0.8;
        }
        100% {
            transform: translateY(0px) rotate(0deg);
            opacity: 1;
        }
    }
    
    @keyframes spin {
        0% {
            transform: rotate(0deg);
        }
        100% {
            transform: rotate(360deg);
        }
    }
    
    @keyframes pulse {
        0%, 100% {
            opacity: 1;
        }
        50% {
            opacity: 0.5;
        }
    }
    
    .flight-spinner-container {
        background: rgba(26, 35, 126, 0.05);
        border: 1px solid rgba(26, 35, 126, 0.1);
        border-radius: 8px;
        backdrop-filter: blur(10px);
    }
    
    .loading-overlay {
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(255, 255, 255, 0.9);
        display: flex;
        justify-content: center;
        alignItems: center;
        z-index: 1000;
        border-radius: 8px;
    }
    """
