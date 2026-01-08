#!/bin/bash
#
# UEM Agent Installation Script
# Installs and configures the UEM agent on Linux endpoints
#

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== UEM Agent Installation ===${NC}"

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}Error: This script must be run as root${NC}"
    exit 1
fi

# Configuration
UEM_SERVER_URL="${UEM_SERVER_URL:-http://localhost:8000}"
INSTALL_DIR="/opt/uem-agent"
STATE_DIR="/var/lib/uem-agent"
LOG_DIR="/var/log"

echo -e "${YELLOW}Installing UEM Agent...${NC}"

# Create directories
mkdir -p "$INSTALL_DIR"
mkdir -p "$STATE_DIR"

# Copy agent files
echo "Copying agent files to $INSTALL_DIR..."
cp uem_agent.py "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/uem_agent.py"

# Install Python dependencies
echo "Installing Python dependencies..."
if command -v apt-get &> /dev/null; then
    apt-get update -qq
    apt-get install -y -qq python3 python3-pip
fi

pip3 install -q requests

# Install systemd service
echo "Installing systemd service..."
cp uem-agent.service /etc/systemd/system/

# Update service file with correct server URL
sed -i "s|http://uem-server:8000|$UEM_SERVER_URL|g" /etc/systemd/system/uem-agent.service

# Reload systemd
systemctl daemon-reload

# Enable and start service
echo "Enabling and starting UEM agent service..."
systemctl enable uem-agent.service
systemctl start uem-agent.service

# Check status
sleep 2
if systemctl is-active --quiet uem-agent.service; then
    echo -e "${GREEN}✓ UEM Agent installed and running successfully!${NC}"
    echo ""
    echo "Status: $(systemctl is-active uem-agent.service)"
    echo "Logs: journalctl -u uem-agent -f"
    echo "      tail -f /var/log/uem-agent.log"
else
    echo -e "${RED}✗ UEM Agent failed to start${NC}"
    echo "Check logs: journalctl -u uem-agent -n 50"
    exit 1
fi

echo ""
echo -e "${GREEN}Installation complete!${NC}"
