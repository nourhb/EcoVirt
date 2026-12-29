# 🌱 EcoVirt: AI-Driven Dynamic Virtualization Orchestrator

## Screenshots

![Home](screenshots/home.png)

![Mobile](screenshots/mobile.png)

The Dash dashboard running locally. Values shown are the local defaults with no live OpenStack, AWS, Prometheus or blockchain connected.

**Sustainable Hybrid Cloud Data Centers**

EcoVirt is an intelligent orchestration system that uses Reinforcement Learning (RL) to optimize VM placement across hybrid cloud environments (OpenStack + AWS), reducing energy consumption and carbon footprint while maintaining performance.

## 🚀 Features

- **🤖 AI-Powered Orchestration**: Reinforcement Learning (PPO) agent for intelligent VM migration decisions
- **☁️ Hybrid Cloud Support**: Seamless integration with OpenStack (on-prem) and AWS (cloud bursting)
- **📊 Real-time Monitoring**: Prometheus + Grafana for metrics and visualization
- **🌍 Carbon Tracking**: Blockchain-based (Ethereum Sepolia) + IPFS logging for transparency
- **📈 Live Dashboard**: Real-time Dash dashboard with energy metrics and migration logs
- **⚡ Energy Optimization**: Dynamic PUE (Power Usage Effectiveness) tracking and optimization
- **🔄 Live Migration**: Zero-downtime VM migration between on-prem and cloud

## 📋 Architecture

```
┌─────────────────┐
│   Dashboard     │ (Dash + Plotly)
│   Port: 8050    │
└────────┬────────┘
         │
┌────────▼────────┐
│  Orchestrator   │ (RL Agent + Migration Logic)
│   main.py       │
└────────┬────────┘
         │
    ┌────┴────┬──────────┬──────────┐
    │         │          │          │
┌───▼───┐ ┌──▼───┐  ┌───▼────┐ ┌──▼──────┐
│OpenStack│ │ AWS │  │Prometheus│ │Blockchain│
│On-Prem │ │Cloud│  │:9090    │ │+ IPFS   │
└────────┘ └─────┘  └─────────┘ └─────────┘
```

## 🛠️ Installation

### Prerequisites

- Python 3.11+
- Docker & Docker Compose (optional)
- OpenStack access (optional, for on-prem)
- AWS credentials (optional, for cloud bursting)
- Ethereum Sepolia testnet access (optional, for blockchain)

### Quick Start

1. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd EcoVirt
   chmod +x setup.sh
   ./setup.sh
   ```

2. **Configure Credentials**
   ```bash
   # Edit credentials
   cp config/credentials.json.example config/credentials.json
   nano config/credentials.json
   
   # Or use environment variables
   cp .env.example .env
   nano .env
   ```

3. **Train RL Agent** (Optional)
   ```bash
   python main.py --train --timesteps 10000
   ```

4. **Run with Docker Compose** (Recommended)
   ```bash
   docker-compose up --build
   ```

5. **Run Manually**
   ```bash
   # Terminal 1: Orchestrator
   python main.py
   
   # Terminal 2: Dashboard
   python dashboard/app.py
   
   # Terminal 3: Prometheus (Docker)
   docker run -p 9090:9090 -v $(pwd)/monitoring/prometheus.yml:/etc/prometheus/prometheus.yml prom/prometheus
   
   # Terminal 4: Grafana (Docker)
   docker run -p 3000:3000 grafana/grafana
   ```

## 📖 Usage

### Training the RL Agent

```bash
# Train for 10,000 timesteps
python main.py --train --timesteps 10000

# Model will be saved to ecovirt_rl_agent.zip
```

### Running the Orchestrator

```bash
# Continuous mode (default)
python main.py

# Run specific number of episodes
python main.py --episodes 10

# Train and run
python main.py --train --timesteps 5000 --episodes 20
```

### Accessing Services

- **Dashboard**: http://localhost:8050
- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090
- **Node Exporter**: http://localhost:9100/metrics

## 🔧 Configuration

### Environment Variables

Create a `.env` file or set environment variables:

```bash
# OpenStack
OPENSTACK_AUTH_URL=http://localhost:5000/v3
OPENSTACK_USERNAME=admin
OPENSTACK_PASSWORD=your_password

# AWS
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret

# Blockchain
ETHEREUM_RPC_URL=https://sepolia.infura.io/v3/YOUR_KEY
CONTRACT_ADDRESS=0x...
PRIVATE_KEY=your_private_key

# Monitoring
LOG_LEVEL=INFO
DATABASE_URL=sqlite:///data/ecovirt.db
```

### Terraform Infrastructure

Deploy infrastructure with Terraform:

```bash
cd infra/terraform
terraform init
terraform plan
terraform apply
```

## 📊 Monitoring

### Metrics Collected

- **PUE** (Power Usage Effectiveness)
- **Energy Consumption** (kWh)
- **CO2 Saved** (kg)
- **VM Migration Count**
- **RL Agent Reward**
- **CPU/Memory Usage**
- **Migration Latency**

### Grafana Dashboards

Import the pre-built dashboard from `monitoring/grafana/dashboard.json`:

1. Go to Grafana (http://localhost:3000)
2. Configuration → Data Sources → Add Prometheus
3. Dashboards → Import → Upload `dashboard.json`

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest

# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_rl_agent.py -v
```

## 📁 Project Structure

```
ecovirt/
├── main.py                 # Main orchestrator loop
├── orchestrator/          # Core orchestration logic
│   ├── agent.py          # RL agent
│   ├── predictor.py      # Workload prediction
│   ├── migrator.py       # VM migration
│   └── carbon_tracker.py # Blockchain logging
├── infra/                 # Infrastructure as Code
│   ├── terraform/        # Terraform configs
│   └── aws_burst.py      # AWS management
├── monitoring/            # Monitoring stack
│   ├── prometheus.yml    # Prometheus config
│   └── grafana/          # Grafana dashboards
├── dashboard/             # Dash dashboard
│   ├── app.py           # Main dashboard
│   └── components/       # Dashboard components
├── workloads/             # Workload generators
├── tests/                 # Test suite
├── config/                # Configuration
├── utils/                 # Utilities
└── requirements.txt       # Dependencies
```

## 🔐 Security

- **Never commit** `credentials.json` or `.env` files
- Use environment variables in production
- Rotate API keys regularly
- Use IAM roles for AWS when possible
- Secure blockchain private keys

## 🌍 Blockchain Integration

EcoVirt uses Ethereum Sepolia testnet for immutable carbon logging:

1. **Contract Deployment**: Deploy `CarbonLog.sol` to Sepolia
2. **IPFS**: Store detailed migration metadata on IPFS
3. **Transparency**: All migrations are logged with energy savings

Example contract interaction:
```python
from orchestrator.carbon_tracker import CarbonTracker

tracker = CarbonTracker()
tracker.log_migration(
    vm_id="vm-001",
    energy_saved_kwh=0.5,
    from_node="onprem",
    to_node="aws"
)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- **Stable-Baselines3** for RL algorithms
- **OpenStack** for on-premises virtualization
- **AWS** for cloud infrastructure
- **Prometheus & Grafana** for monitoring
- **Dash & Plotly** for visualization

## 📞 Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check the documentation
- Review the test suite for examples

## 🚧 Roadmap

- [ ] Multi-cloud support (Azure, GCP)
- [ ] Advanced RL algorithms (SAC, TD3)
- [ ] Real-time cost optimization
- [ ] Kubernetes integration
- [ ] Advanced workload prediction (LSTM)
- [ ] Multi-objective optimization
- [ ] Web UI improvements

---

**Built with ❤️ for sustainable cloud computing**

