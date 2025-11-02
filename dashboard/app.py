"""EcoVirt Dashboard - Real-time monitoring and control."""
import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go
from utils.metrics import get_pue, get_migration_count, collect_node_metrics
from orchestrator.carbon_tracker import CarbonTracker
from dashboard.components.energy_chart import create_energy_chart
from dashboard.components.migration_log import create_migration_log_table
from utils.logger import setup_logger

logger = setup_logger("dashboard")

# Initialize Dash app
app = dash.Dash(
    __name__,
    title="EcoVirt: AI-Driven Green Virtualization",
    update_title=None
)

# Initialize carbon tracker
carbon_tracker = CarbonTracker()

# App layout
app.layout = html.Div([
    html.Div([
        html.H1(
            "🌱 EcoVirt: AI-Driven Dynamic Virtualization Orchestrator",
            style={
                'textAlign': 'center',
                'color': '#2ca02c',
                'marginBottom': '30px',
                'fontSize': '32px'
            }
        ),
        html.P(
            "Sustainable Hybrid Cloud Data Centers",
            style={
                'textAlign': 'center',
                'color': '#666',
                'fontSize': '18px',
                'marginBottom': '40px'
            }
        )
    ]),
    
    html.Div([
        html.Div([
            dcc.Graph(id='pue-gauge', style={'height': '300px'}),
        ], className='six columns'),
        
        html.Div([
            dcc.Graph(id='co2-saved-gauge', style={'height': '300px'}),
        ], className='six columns'),
    ], className='row'),
    
    html.Div([
        html.Div([
            html.H3("Migration Statistics", style={'textAlign': 'center'}),
            html.Div(id='migration-stats', style={'textAlign': 'center', 'fontSize': '24px'})
        ], className='six columns'),
        
        html.Div([
            html.H3("Total Energy Saved", style={'textAlign': 'center'}),
            html.Div(id='energy-saved', style={'textAlign': 'center', 'fontSize': '24px'})
        ], className='six columns'),
    ], className='row', style={'marginTop': '30px', 'marginBottom': '30px'}),
    
    html.Div([
        dcc.Graph(id='energy-chart', style={'height': '500px'}),
    ], className='row'),
    
    html.Div([
        html.H3("Recent Migration Log", style={'marginTop': '30px'}),
        html.Div(id='migration-log'),
    ], className='row'),
    
    dcc.Interval(
        id='interval-component',
        interval=5000,  # Update every 5 seconds
        n_intervals=0
    )
], style={'padding': '20px', 'fontFamily': 'Arial, sans-serif'})

@app.callback(
    [
        Output('pue-gauge', 'figure'),
        Output('co2-saved-gauge', 'figure'),
        Output('migration-stats', 'children'),
        Output('energy-saved', 'children'),
        Output('energy-chart', 'figure'),
        Output('migration-log', 'children')
    ],
    [Input('interval-component', 'n_intervals')]
)
def update_dashboard(n):
    """Update dashboard with latest metrics."""
    try:
        # Get current PUE
        pue = get_pue()
        
        # Get migration count
        migration_count = get_migration_count()
        
        # Get CO2 saved
        co2_saved = carbon_tracker.get_total_co2_saved()
        
        # Create PUE gauge
        pue_fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=pue,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "PUE (Power Usage Effectiveness)", 'font': {'size': 20}},
            delta={'reference': 1.5, 'increasing': {'color': "red"}, 'decreasing': {'color': "green"}},
            gauge={
                'axis': {'range': [None, 3.0]},
                'bar': {'color': "darkgreen" if pue < 1.5 else "orange" if pue < 2.0 else "red"},
                'steps': [
                    {'range': [0, 1.5], 'color': "lightgreen"},
                    {'range': [1.5, 2.0], 'color': "yellow"},
                    {'range': [2.0, 3.0], 'color': "lightcoral"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 2.0
                }
            }
        ))
        pue_fig.update_layout(height=300, margin=dict(l=20, r=20, t=40, b=20))
        
        # Create CO2 saved gauge
        co2_fig = go.Figure(go.Indicator(
            mode="number+delta",
            value=co2_saved,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "CO₂ Saved (kg)", 'font': {'size': 20}},
            delta={'position': "top", 'reference': 0},
            number={'font': {'size': 40}, 'suffix': " kg"}
        ))
        co2_fig.update_layout(height=300, margin=dict(l=20, r=20, t=40, b=20))
        
        # Create energy chart
        energy_fig = create_energy_chart(hours=24)
        
        # Migration log table
        migration_table = create_migration_log_table()
        
        return (
            pue_fig,
            co2_fig,
            f"📊 {migration_count}",
            f"⚡ {co2_saved * 2:.2f} kWh",
            energy_fig,
            migration_table
        )
    
    except Exception as e:
        logger.error(f"Dashboard update error: {e}")
        # Return empty figures on error
        empty_fig = go.Figure()
        return empty_fig, empty_fig, "Error", "Error", empty_fig, html.Div("Error loading data")

if __name__ == '__main__':
    logger.info("Starting EcoVirt Dashboard on port 8050")
    app.run_server(debug=True, host='0.0.0.0', port=8050)

