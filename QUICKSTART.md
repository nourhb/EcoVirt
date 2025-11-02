# EcoVirt Quick Start Guide

## 5-Minute Setup

### Prerequisites Check
```bash
python3 --version  # Should be 3.11+
docker --version    # Optional but recommended
```

### Step 1: Install Dependencies
```bash
# Create virtual environment
python3 -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### Step 2: Configure (Optional)
```bash
# Copy example files
cp config/credentials.json.example config/credentials.json
cp .env.example .env

# Edit with your credentials (optional for demo)
# nano config/credentials.json
# nano .env
```

### Step 3: Run with Docker (Easiest)
```bash
docker-compose up --build
```

Access:
- Dashboard: http://localhost:8050
- Grafana: http://localhost:3000 (admin/admin)
- Prometheus: http://localhost:9090

### Step 4: Run Manually (Alternative)

**Terminal 1 - Orchestrator:**
```bash
python main.py
```

**Terminal 2 - Dashboard:**
```bash
python dashboard/app.py
```

**Terminal 3 - Prometheus:**
```bash
docker run -p 9090:9090 -v $(pwd)/monitoring/prometheus.yml:/etc/prometheus/prometheus.yml prom/prometheus
```

**Terminal 4 - Grafana:**
```bash
docker run -p 3000:3000 grafana/grafana
```

### Step 5: Train RL Agent (Optional)
```bash
python main.py --train --timesteps 5000
```

### Step 6: Generate Workload (Testing)
```bash
python -c "from workloads.generator import WorkloadGenerator; g = WorkloadGenerator('spike'); g.start(); import time; time.sleep(60); g.stop()"
```

## Verify Installation

```bash
# Check imports
python -c "from orchestrator.agent import EcoVirtEnv; print('✅ RL Agent OK')"
python -c "from dashboard.app import app; print('✅ Dashboard OK')"
python -c "from orchestrator.carbon_tracker import CarbonTracker; print('✅ Carbon Tracker OK')"

# Run tests
pytest tests/ -v
```

## Troubleshooting

### "Module not found" errors
```bash
pip install -r requirements.txt
```

### Dashboard not loading
- Check port 8050 is free
- Check logs: `python dashboard/app.py`

### Prometheus connection failed
- Ensure Prometheus is running
- Check `monitoring/prometheus.yml` path

### RL agent not working
- Install stable-baselines3: `pip install stable-baselines3[extra]`
- Or use dummy agent (automatic fallback)

## Next Steps

1. **Train the agent**: `python main.py --train`
2. **View dashboard**: http://localhost:8050
3. **Monitor metrics**: http://localhost:9090
4. **Read full docs**: See README.md
5. **Run demo**: See DEMO_SCRIPT.md

## Common Commands

```bash
# Train agent
python main.py --train --timesteps 10000

# Run orchestrator
python main.py

# Run specific episodes
python main.py --episodes 10

# Start dashboard
python dashboard/app.py

# Run tests
pytest tests/ -v

# Generate workload
python workloads/generator.py
```

## Configuration Files

- `.env` - Environment variables
- `config/credentials.json` - Cloud credentials
- `config/settings.py` - Application settings
- `monitoring/prometheus.yml` - Prometheus config
- `docker-compose.yml` - Docker services

## Support

- Full documentation: `README.md`
- Demo script: `DEMO_SCRIPT.md`
- Project summary: `PROJECT_SUMMARY.md`

