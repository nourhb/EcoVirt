"""Configuration settings for EcoVirt."""
import os
from dotenv import load_dotenv

load_dotenv()

# OpenStack Configuration
OPENSTACK_AUTH_URL = os.getenv("OPENSTACK_AUTH_URL", "http://localhost:5000/v3")
OPENSTACK_USERNAME = os.getenv("OPENSTACK_USERNAME", "admin")
OPENSTACK_PASSWORD = os.getenv("OPENSTACK_PASSWORD", "")
OPENSTACK_PROJECT_NAME = os.getenv("OPENSTACK_PROJECT_NAME", "admin")
OPENSTACK_REGION = os.getenv("OPENSTACK_REGION", "RegionOne")
OPENSTACK_IMAGE_ID = os.getenv("OPENSTACK_IMAGE_ID", "")
OPENSTACK_FLAVOR_ID = os.getenv("OPENSTACK_FLAVOR_ID", "")

# AWS Configuration
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "")
AWS_AMI_ID = os.getenv("AWS_AMI_ID", "ami-0c55b159cbfafe1f0")
AWS_INSTANCE_TYPE = os.getenv("AWS_INSTANCE_TYPE", "t3.medium")

# Blockchain Configuration
ETHEREUM_RPC_URL = os.getenv("ETHEREUM_RPC_URL", "https://sepolia.infura.io/v3/YOUR_KEY")
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS", "")
PRIVATE_KEY = os.getenv("PRIVATE_KEY", "")
IPFS_API_URL = os.getenv("IPFS_API_URL", "/ip4/127.0.0.1/tcp/5001")

# Monitoring
PROMETHEUS_PORT = int(os.getenv("PROMETHEUS_PORT", "9090"))
GRAFANA_PORT = int(os.getenv("GRAFANA_PORT", "3000"))
DASHBOARD_PORT = int(os.getenv("DASHBOARD_PORT", "8050"))

# Energy Metrics
BASE_PUE_ONPREM = float(os.getenv("BASE_PUE_ONPREM", "1.8"))
BASE_PUE_CLOUD = float(os.getenv("BASE_PUE_CLOUD", "1.2"))
CO2_PER_KWH = float(os.getenv("CO2_PER_KWH", "0.5"))  # kg CO2 per kWh

# RL Agent
RL_MODEL_PATH = os.getenv("RL_MODEL_PATH", "ecovirt_rl_agent")
RL_TRAINING_TIMESTEPS = int(os.getenv("RL_TRAINING_TIMESTEPS", "10000"))

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///ecovirt.db")

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

