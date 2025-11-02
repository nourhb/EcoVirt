#!/bin/bash
# Node Exporter Setup Script for EcoVirt

set -e

NODE_EXPORTER_VERSION="1.7.0"
NODE_EXPORTER_URL="https://github.com/prometheus/node_exporter/releases/download/v${NODE_EXPORTER_VERSION}/node_exporter-${NODE_EXPORTER_VERSION}.linux-amd64.tar.gz"
INSTALL_DIR="/opt/node_exporter"
SERVICE_USER="prometheus"

echo "=== Installing Node Exporter v${NODE_EXPORTER_VERSION} ==="

# Create installation directory
mkdir -p $INSTALL_DIR
cd /tmp

# Download and extract
echo "Downloading Node Exporter..."
wget -q $NODE_EXPORTER_URL
tar xzf node_exporter-*.tar.gz

# Move to installation directory
mv node_exporter-${NODE_EXPORTER_VERSION}.linux-amd64/* $INSTALL_DIR/
rm -rf node_exporter-*

# Create systemd service
cat > /etc/systemd/system/node_exporter.service << EOF
[Unit]
Description=Prometheus Node Exporter
After=network.target

[Service]
User=$SERVICE_USER
Group=$SERVICE_USER
Type=simple
ExecStart=$INSTALL_DIR/node_exporter
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Create user if doesn't exist
if ! id "$SERVICE_USER" &>/dev/null; then
    useradd --no-create-home --shell /bin/false $SERVICE_USER
fi

# Set permissions
chown -R $SERVICE_USER:$SERVICE_USER $INSTALL_DIR

# Enable and start service
systemctl daemon-reload
systemctl enable node_exporter
systemctl start node_exporter

echo "=== Node Exporter installed and started ==="
echo "Access metrics at: http://localhost:9100/metrics"
echo "Verify: systemctl status node_exporter"

