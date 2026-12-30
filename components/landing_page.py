"""Landing page component with flight image and gradient filter"""

from dash import html, dcc


def create_landing_page():
    """Create the landing page with flight image and gradient overlay"""
    
    return html.Div([
        # Background with flight image and gradient overlay
        html.Div([
            html.Img(
                src="/assets/flight.png",
                style={
                    'width': '100%',
                    'height': '100vh',
                    'objectFit': 'cover',
                    'position': 'absolute',
                    'top': '0',
                    'left': '0',
                    'zIndex': '1'
                }
            ),
            # Gradient overlay matching app theme
            html.Div(
                style={
                    'position': 'absolute',
                    'top': '0',
                    'left': '0',
                    'width': '100%',
                    'height': '100vh',
                    'background': 'linear-gradient(135deg, rgba(26, 35, 126, 0.85) 0%, rgba(0, 0, 81, 0.75) 50%, rgba(255, 111, 0, 0.65) 100%)',
                    'zIndex': '2'
                }
            ),
            # Content overlay
            html.Div([
                # Main content container
                html.Div([
                    # Title
                    html.H1(
                        "Flight Data Analytics",
                        style={
                            'color': 'white',
                            'fontSize': '4rem',
                            'fontWeight': 'bold',
                            'textAlign': 'center',
                            'marginBottom': '1rem',
                            'textShadow': '2px 2px 4px rgba(0,0,0,0.5)',
                            'animation': 'fadeInDown 1s ease-out'
                        }
                    ),
                    
                    # Subtitle
                    html.P(
                        "Explore comprehensive flight data analysis with advanced visualization tools",
                        style={
                            'color': 'white',
                            'fontSize': '1.5rem',
                            'textAlign': 'center',
                            'marginBottom': '3rem',
                            'textShadow': '1px 1px 2px rgba(0,0,0,0.5)',
                            'animation': 'fadeInUp 1s ease-out 0.5s both'
                        }
                    ),
                    
                    # Enter button
                    html.Button(
                        "Enter Dashboard",
                        id="enter-button",
                        n_clicks=0,
                        style={
                            'backgroundColor': '#ff6f00',
                            'color': 'white',
                            'border': 'none',
                            'padding': '1rem 3rem',
                            'fontSize': '1.25rem',
                            'fontWeight': 'bold',
                            'borderRadius': '50px',
                            'cursor': 'pointer',
                            'transition': 'all 0.3s ease',
                            'boxShadow': '0 4px 15px rgba(255, 111, 0, 0.3)',
                            'animation': 'fadeInUp 1s ease-out 1s both',
                            'margin': '0 auto',
                            'display': 'block'
                        }
                    ),
                    
                    # Hidden div for redirect
                    html.Div(id="landing-redirect", style={'display': 'none'})
                    
                ], style={
                    'position': 'relative',
                    'zIndex': '3',
                    'display': 'flex',
                    'flexDirection': 'column',
                    'justifyContent': 'center',
                    'alignItems': 'center',
                    'height': '100vh',
                    'padding': '2rem'
                }),
                
                # Credit in bottom right
                html.Div(
                    "Made by Dhatrija Sukasi",
                    style={
                        'position': 'absolute',
                        'bottom': '20px',
                        'right': '20px',
                        'color': 'rgba(255, 255, 255, 0.7)',
                        'fontSize': '0.8rem',
                        'zIndex': '4',
                        'fontFamily': 'Segoe UI, Tahoma, Geneva, Verdana, sans-serif'
                    }
                )
            ])
        ], style={
            'position': 'relative',
            'width': '100%',
            'height': '100vh',
            'overflow': 'hidden'
        })
    ])


def landing_page_css():
    """Additional CSS for landing page animations and styles"""
    return """
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    #enter-button:hover {
        background-color: #ffa040 !important;
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(255, 111, 0, 0.4) !important;
    }
    
    #enter-button:active {
        transform: translateY(0);
        box-shadow: 0 2px 10px rgba(255, 111, 0, 0.3) !important;
    }
    
    body {
        margin: 0;
        padding: 0;
        overflow-x: hidden;
    }
    
    .landing-container {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    """
