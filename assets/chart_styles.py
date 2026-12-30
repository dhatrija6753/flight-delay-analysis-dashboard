# assets/chart_styles.py
import plotly.graph_objects as go
import plotly.io as pio

# ===== CHART COLOR PALETTES =====
# Professional color palettes for different chart types
COLOR_PALETTES = {
    'sequential': [
        '#1a237e', '#283593', '#303f9f', '#3949ab',
        '#3f51b5', '#5c6bc0', '#7986cb', '#9fa8da'
    ],
    'diverging': [
        '#1a237e', '#3949ab', '#7986cb', '#c5cae9',
        '#ffcc80', '#ffb74d', '#ff9800', '#f57c00'
    ],
    'categorical': [
        '#1a237e',  # Primary blue
        '#ff6f00',  # Secondary orange
        '#2e7d32',  # Green
        '#6a1b9a',  # Purple
        '#c62828',  # Red
        '#0277bd',  # Light blue
        '#f9a825',  # Yellow
        '#5d4037'   # Brown
    ],
    'flight_delay': [
        '#1a237e',  # On-time/early (dark blue)
        '#3949ab',  # Minor delay
        '#5c6bc0',  # Moderate delay
        '#7986cb',  # Significant delay
        '#ff9800',  # High delay (orange)
        '#ff5722',  # Very high delay
        '#d32f2f'   # Extreme delay (red)
    ]
}

# ===== CHART TEMPLATES =====
def create_chart_template(template_name='flight_delay'):
    """Create a custom chart template"""

    template = go.layout.Template()

    # Layout defaults
    template.layout = go.Layout(
        # Colors
        colorway=COLOR_PALETTES['categorical'],

        # Fonts
        font=dict(
            family="'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
            size=14,
            color="#212529"
        ),

        # Title
        title=dict(
            font=dict(size=24, color='#1a237e'),
            x=0.05,
            y=0.95,
            xanchor='left',
            yanchor='top'
        ),

        # Axis
        xaxis=dict(
            title=dict(font=dict(size=14, color='#495057')),
            tickfont=dict(size=12, color='#6c757d'),
            gridcolor='#e9ecef',
            linecolor='#dee2e6',
            mirror=True,
            showline=True
        ),

        yaxis=dict(
            title=dict(font=dict(size=14, color='#495057')),
            tickfont=dict(size=12, color='#6c757d'),
            gridcolor='#e9ecef',
            linecolor='#dee2e6',
            mirror=True,
            showline=True
        ),

        # Legend
        legend=dict(
            bgcolor='rgba(255, 255, 255, 0.9)',
            bordercolor='#dee2e6',
            borderwidth=1,
            font=dict(size=12, color='#495057'),
            x=1.02,
            y=1,
            xanchor='left',
            yanchor='top'
        ),

        # Margin
        margin=dict(l=80, r=80, t=80, b=80),

        # Plot background
        plot_bgcolor='white',
        paper_bgcolor='white',

        # Hover
        hovermode='closest',
        hoverlabel=dict(
            bgcolor='white',
            font_size=12,
            font_family="'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
            bordercolor='#dee2e6'
        )
    )

    # Bar chart defaults
    template.data.bar = [
        go.Bar(
            marker=dict(
                line=dict(width=0)
            ),
            textposition='auto'
        )
    ]

    # Scatter defaults
    template.data.scatter = [
        go.Scatter(
            mode='markers',
            marker=dict(size=10, opacity=0.7, line=dict(width=1, color='white'))
        )
    ]

    # Histogram defaults
    template.data.histogram = [
        go.Histogram(
            marker=dict(line=dict(width=1, color='white')),
            opacity=0.8
        )
    ]

    # Box plot defaults
    template.data.box = [
        go.Box(
            boxpoints='outliers',
            jitter=0.3,
            pointpos=-1.8,
            marker=dict(size=4, opacity=0.7),
            line=dict(width=2)
        )
    ]

    return template

# Register the template
pio.templates['flight_delay'] = create_chart_template()
pio.templates.default = 'flight_delay'

# ===== CHART HELPER FUNCTIONS =====
def format_chart(fig, chart_type='general', title=None, xaxis_title=None, yaxis_title=None):
    """Apply consistent formatting to a chart"""

    # Update layout with consistent styling
    fig.update_layout(
        template='flight_delay',
        title=title,
        xaxis_title=xaxis_title,
        yaxis_title=yaxis_title,
        hoverlabel=dict(
            bgcolor="white",
            font_size=12,
            font_family="'Segoe UI', Tahoma, Geneva, Verdana, sans-serif"
        )
    )

    # Chart type specific formatting
    if chart_type == 'histogram':
        fig.update_layout(
            bargap=0.1,
            barmode='overlay'
        )
    elif chart_type == 'box':
        fig.update_layout(
            boxmode='group',
            showlegend=False
        )
    elif chart_type == 'scatter':
        fig.update_layout(
            showlegend=True
        )

    return fig

def create_annotated_chart(fig, annotations):
    """Add annotations to chart"""
    fig.update_layout(
        annotations=annotations
    )
    return fig

def add_watermark(fig, text="Flight Delay Analysis"):
    """Add a subtle watermark"""
    fig.add_annotation(
        text=text,
        xref="paper", yref="paper",
        x=0.5, y=0.5,
        showarrow=False,
        font=dict(size=40, color="rgba(128,128,128,0.1)"),
        textangle=-30
    )
    return fig

def create_delay_gradient_colorscale(min_delay, max_delay):
    """Create a colorscale for delay visualizations"""
    return [
        [0, '#1a237e'],      # Minimal delay - dark blue
        [0.25, '#5c6bc0'],   # Low delay
        [0.5, '#ffcc80'],    # Moderate delay
        [0.75, '#ff9800'],   # High delay
        [1, '#d32f2f']       # Extreme delay - red
    ]