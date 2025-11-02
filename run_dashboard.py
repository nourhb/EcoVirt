"""Quick script to test dashboard without blocking."""
import sys
import time
from dashboard.app import app

if __name__ == "__main__":
    print("Starting EcoVirt Dashboard...")
    print("Access at: http://localhost:8050")
    print("Press Ctrl+C to stop")
    
    try:
        # Run in development mode
        app.run_server(debug=False, host='0.0.0.0', port=8050, use_reloader=False)
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
        sys.exit(0)

