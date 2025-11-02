# EcoVirt Demo Script

## Overview
This script demonstrates the full capabilities of EcoVirt: AI-driven VM orchestration for sustainable hybrid cloud data centers.

## Demo Flow (10 minutes)

### 1. Introduction (1 min)
**What is EcoVirt?**
- AI-powered virtualization orchestrator
- Reduces energy consumption and carbon footprint
- Hybrid cloud: OpenStack (on-prem) + AWS (cloud)
- Blockchain-verified carbon tracking

**Key Features:**
- Reinforcement Learning for intelligent decisions
- Real-time monitoring dashboard
- Zero-downtime live migration
- Transparent carbon logging on blockchain

### 2. Setup & Configuration (1 min)
```bash
# Show project structure
ls -la

# Show configuration
cat .env.example
cat config/credentials.json.example

# Initialize (already done)
# ./setup.sh
```

### 3. Training the RL Agent (2 min)
```bash
# Train the agent
python main.py --train --timesteps 10000

# Show training progress
# Agent learns optimal migration strategies
```

**What's happening:**
- Agent learns from environment feedback
- Optimizes for: Energy efficiency, Cost, Performance
- Saves model to `ecovirt_rl_agent.zip`

### 4. Running the Orchestrator (2 min)
```bash
# Start orchestrator
python main.py

# In another terminal, generate workload
python -c "from workloads.generator import WorkloadGenerator; g = WorkloadGenerator('spike'); g.start(); import time; time.sleep(60); g.stop()"
```

**Observations:**
- Agent monitors workload
- Makes migration decisions
- Logs to blockchain
- Updates metrics

### 5. Dashboard Demonstration (2 min)
```bash
# Start dashboard (if not already running)
python dashboard/app.py

# Open browser: http://localhost:8050
```

**Show:**
- Real-time PUE gauge (Power Usage Effectiveness)
- CO2 saved counter
- Energy consumption charts
- Migration log table
- RL reward trends

**Key Metrics:**
- PUE < 1.5 = Excellent (green)
- PUE 1.5-2.0 = Good (yellow)
- PUE > 2.0 = Poor (red)

### 6. Monitoring Stack (1 min)
```bash
# Prometheus: http://localhost:9090
# Grafana: http://localhost:3000 (admin/admin)
```

**Show:**
- Prometheus metrics query: `ecovirt_pue`
- Grafana dashboard with all metrics
- Historical trends

### 7. Blockchain Integration (1 min)
```bash
# Show carbon tracker
python -c "
from orchestrator.carbon_tracker import CarbonTracker
tracker = CarbonTracker()
result = tracker.log_migration('vm-demo', 0.5, 'onprem', 'aws')
print(result)
"
```

**Explain:**
- Migration data stored on IPFS
- Hash logged to Ethereum (Sepolia testnet)
- Immutable, transparent carbon tracking
- Verifiable sustainability claims

### 8. Live Migration Demo (30 sec)
```bash
# Trigger migration manually
python -c "
from orchestrator.migrator import VMMigrator
m = VMMigrator()
m.migrate_vm('vm-demo', 'aws', 'onprem')
"
```

**Show:**
- Migration in dashboard
- Zero downtime
- Energy savings logged

### 9. Testing (30 sec)
```bash
# Run test suite
pytest tests/ -v

# Show test coverage
# pytest tests/ --cov=orchestrator --cov=utils
```

### 10. Closing & Results (30 sec)
**Summary:**
- ✅ AI-powered orchestration working
- ✅ Real-time monitoring active
- ✅ Carbon tracking on blockchain
- ✅ Energy savings achieved
- ✅ Dashboard showing live metrics

**Impact:**
- X% reduction in PUE
- Y kg CO2 saved
- Z successful migrations

## Quick Start Commands

```bash
# Full stack with Docker
docker-compose up --build

# Or manual:
python main.py &              # Orchestrator
python dashboard/app.py &      # Dashboard
# Prometheus & Grafana via docker-compose
```

## Demo Tips

1. **Prepare beforehand:**
   - Train agent: `python main.py --train`
   - Start all services
   - Have credentials configured (optional)

2. **During demo:**
   - Start with dashboard (most visual)
   - Show metrics updating in real-time
   - Trigger workload spikes to show AI response
   - Demonstrate migration in action

3. **Highlight:**
   - AI decision-making
   - Energy efficiency gains
   - Blockchain transparency
   - Real-time monitoring

4. **Troubleshooting:**
   - If RL agent not available, show dummy agent fallback
   - If blockchain unavailable, show local logging
   - If OpenStack/AWS unavailable, show simulated mode

## Scripted Demo (Automated)

```python
# demo.py
import time
from workloads.generator import WorkloadGenerator
from orchestrator.agent import EcoVirtEnv, create_agent
from orchestrator.migrator import VMMigrator

print("=== EcoVirt Automated Demo ===")

# Initialize
env = EcoVirtEnv()
agent = create_agent(env)
migrator = VMMigrator()
workload = WorkloadGenerator("spike")

print("1. Starting workload generator...")
workload.start()
time.sleep(10)

print("2. Running orchestrator for 30 seconds...")
state, _ = env.reset()
for i in range(6):
    action, _ = agent.predict(state, deterministic=False)
    state, reward, _, _, info = env.step(action)
    print(f"   Step {i+1}: Action={action}, Reward={reward:.2f}")
    time.sleep(5)

workload.stop()
print("3. Demo complete!")
print(f"   Total migrations: {info.get('migration_count', 0)}")
print(f"   Energy saved: {info.get('energy_saved', 0):.3f} kWh")
```

Run: `python demo.py`

