#!/bin/bash
# EcoVirt Setup Script
# This script sets up the entire EcoVirt environment

set -e

echo "=== EcoVirt Setup Script ==="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version | grep -q "3.11\|3.12" || {
    echo "Error: Python 3.11+ required"
    exit 1
}

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create data directories
echo "Creating data directories..."
mkdir -p data logs

# Initialize database
echo "Initializing database..."
python3 -c "
from utils.metrics import engine, Base
Base.metadata.create_all(engine)
print('Database initialized')
"

# Copy credentials template if needed
if [ ! -f "config/credentials.json" ]; then
    echo "Creating credentials template..."
    cp config/credentials.json.example config/credentials.json
    echo "⚠️  Please edit config/credentials.json with your credentials"
fi

# Create .env file if needed
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cat > .env << EOF
# OpenStack Configuration
OPENSTACK_AUTH_URL=http://localhost:5000/v3
OPENSTACK_USERNAME=admin
OPENSTACK_PASSWORD=
OPENSTACK_PROJECT_NAME=admin

# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=

# Blockchain Configuration
ETHEREUM_RPC_URL=https://sepolia.infura.io/v3/YOUR_KEY
CONTRACT_ADDRESS=
PRIVATE_KEY=
IPFS_API_URL=/ip4/127.0.0.1/tcp/5001

# Monitoring
LOG_LEVEL=INFO
DATABASE_URL=sqlite:///data/ecovirt.db
EOF
    echo "⚠️  Please edit .env with your configuration"
fi

# Check Docker (optional)
if command -v docker &> /dev/null; then
    echo "Docker detected - you can use docker-compose"
    docker --version
else
    echo "⚠️  Docker not found - skipping Docker setup"
fi

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Edit config/credentials.json with your OpenStack/AWS credentials"
echo "2. Edit .env with your configuration"
echo "3. Train the RL agent: python main.py --train"
echo "4. Run orchestrator: python main.py"
echo "5. Start dashboard: python dashboard/app.py"
echo ""
echo "Or use Docker Compose:"
echo "  docker-compose up --build"

