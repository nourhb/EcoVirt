"""Energy consumption chart component."""
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import List, Dict
from utils.metrics import get_recent_energy_saved
from datetime import datetime, timedelta

def create_energy_chart(hours: int = 24) -> go.Figure:
    """Create energy consumption and savings chart."""
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Energy Consumption (kWh)', 'CO2 Saved (kg)'),
        vertical_spacing=0.15
    )
    
    # Generate sample data (in production, query from database)
    timestamps = [
        datetime.now() - timedelta(hours=i) 
        for i in range(hours-1, -1, -1)
    ]
    
    # Energy consumption
    energy_data = [50 + (i % 10) * 5 for i in range(hours)]
    fig.add_trace(
        go.Scatter(
            x=timestamps,
            y=energy_data,
            mode='lines+markers',
            name='Energy (kWh)',
            line=dict(color='#1f77b4', width=2)
        ),
        row=1, col=1
    )
    
    # CO2 saved
    co2_data = [sum(energy_data[:i+1]) * 0.5 / 100 for i in range(hours)]
    fig.add_trace(
        go.Bar(
            x=timestamps,
            y=co2_data,
            name='CO2 Saved (kg)',
            marker_color='#2ca02c'
        ),
        row=2, col=1
    )
    
    fig.update_xaxes(title_text="Time", row=2, col=1)
    fig.update_yaxes(title_text="kWh", row=1, col=1)
    fig.update_yaxes(title_text="kg CO2", row=2, col=1)
    
    fig.update_layout(
        height=600,
        title_text="Energy Metrics",
        showlegend=True
    )
    
    return fig

