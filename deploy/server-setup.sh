#!/bin/bash

set -e

# Configuration
SERVICE_NAME="youtube-api"
REMOTE_USER="ubuntu"
REMOTE_DIR="/home/ubuntu/${SERVICE_NAME}"

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 <server-ip>"
    echo "Example: $0 ec2-35-173-103-83.compute-1.amazonaws.com"
    exit 1
fi

SERVER_IP=$1

echo "🔧 Setting up server for ${SERVICE_NAME} on ${SERVER_IP}"

# One-time server setup
ssh ${REMOTE_USER}@${SERVER_IP} "
    # Update system packages
    sudo apt update && sudo apt upgrade -y
    
    # Install required system packages
    sudo apt install -y python3.11 python3.11-pip python3.11-venv curl build-essential
    
    # Create service directory
    mkdir -p ${REMOTE_DIR}
    
    # Create log directory
    sudo mkdir -p /var/log/${SERVICE_NAME}
    sudo chown ${REMOTE_USER}:${REMOTE_USER} /var/log/${SERVICE_NAME}
    
    # Install Poetry
    if ! command -v poetry &> /dev/null; then
        curl -sSL https://install.python-poetry.org | python3.11 -
    fi
    
    # Add Poetry to PATH
    echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc
    source ~/.bashrc
"

echo "✅ Server setup completed!"
echo ""
echo "Next steps:"
echo "1. Create .env file with secrets:"
echo "   ssh ${REMOTE_USER}@${SERVER_IP}"
echo "   nano ${REMOTE_DIR}/.env"
echo "   # Add: MESH_BEARER_SECRET=your_actual_secret_here"
echo "   chmod 600 ${REMOTE_DIR}/.env"
echo ""
echo "2. Deploy the service:"
echo "   ./deploy.sh production ${SERVER_IP}"