"""Migration log component."""
from dash import html
try:
    from dash import dash_table
except ImportError:
    # Fallback for older dash versions
    import dash_table
from typing import List, Dict
from orchestrator.migrator import VMMigrator

def create_migration_log_table():
    """Create migration log data table."""
    migrator = VMMigrator()
    migrations = migrator.get_migration_stats().get("recent_migrations", [])
    
    # Convert to table format
    data = []
    for mig in migrations[:20]:  # Last 20 migrations
        from datetime import datetime
        data.append({
            "Timestamp": datetime.fromtimestamp(mig["timestamp"]).strftime("%Y-%m-%d %H:%M:%S"),
            "VM ID": mig["vm_id"],
            "From": mig["source"],
            "To": mig["destination"],
            "Duration (s)": f"{mig['duration']:.2f}"
        })
    
    return dash_table.DataTable(
        id='migration-log-table',
        columns=[
            {"name": "Timestamp", "id": "Timestamp"},
            {"name": "VM ID", "id": "VM ID"},
            {"name": "From", "id": "From"},
            {"name": "To", "id": "To"},
            {"name": "Duration (s)", "id": "Duration (s)"}
        ],
        data=data,
        style_cell={'textAlign': 'left', 'padding': '10px'},
        style_header={'backgroundColor': 'rgb(230, 230, 230)', 'fontWeight': 'bold'},
        style_data_conditional=[
            {
                'if': {'row_index': 'odd'},
                'backgroundColor': 'rgb(248, 248, 248)'
            }
        ],
        page_size=10
    )

