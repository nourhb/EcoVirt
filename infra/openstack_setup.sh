#!/bin/bash
# OpenStack Setup Script for EcoVirt
# This script configures OpenStack for VM orchestration

set -e

echo "=== EcoVirt OpenStack Setup ==="

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "Please run as root or with sudo"
    exit 1
fi

# Install DevStack dependencies
echo "Installing dependencies..."
apt-get update
apt-get install -y git python3-pip python3-dev

# Clone DevStack (optional - if setting up from scratch)
# git clone https://opendev.org/openstack/devstack.git /opt/devstack

# Configure Nova for live migration
echo "Configuring Nova for live migration..."
NOVA_CONF="/etc/nova/nova.conf"

if [ -f "$NOVA_CONF" ]; then
    # Enable live migration
    crudini --set $NOVA_CONF DEFAULT live_migration_uri qemu+tcp://%s/system
    crudini --set $NOVA_CONF libvirt live_migration_flag VIR_MIGRATE_UNDEFINE_SOURCE,VIR_MIGRATE_PEER2PEER,VIR_MIGRATE_LIVE,VIR_MIGRATE_TUNNELLED
    
    # Restart Nova services
    systemctl restart nova-compute
    echo "Nova configured for live migration"
else
    echo "Nova config not found - ensure OpenStack is installed"
fi

# Configure Neutron networking
echo "Configuring Neutron..."
NEUTRON_CONF="/etc/neutron/neutron.conf"
if [ -f "$NEUTRON_CONF" ]; then
    systemctl restart neutron-server
    echo "Neutron configured"
fi

# Install OpenStack SDK
echo "Installing OpenStack SDK..."
pip3 install openstacksdk

echo "=== OpenStack setup complete ==="
echo "Next steps:"
echo "1. Configure credentials in config/credentials.json"
echo "2. Test connection: python -c 'import openstacksdk; print(\"OK\")'"

