#!/bin/bash

set -e

# Configuration
SERVICE_NAME="youtube-api"
REMOTE_USER="ubuntu"
REMOTE_DIR="/home/ubuntu/${SERVICE_NAME}"

# Parse arguments
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <environment> <server-ip>"
    echo "Example: $0 production ec2-35-173-103-83.compute-1.amazonaws.com"
    exit 1
fi

ENVIRONMENT=$1
SERVER_IP=$2

echo "🚀 Deploying ${SERVICE_NAME} to ${ENVIRONMENT} (${SERVER_IP})"

# Create backup of existing deployment
echo "📦 Creating backup of existing deployment..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    if [ -d ${REMOTE_DIR} ]; then
        sudo cp -r ${REMOTE_DIR} ${REMOTE_DIR}.backup.\$(date +%Y%m%d_%H%M%S)
    fi
"

# Create remote directories
echo "📁 Creating remote directories..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    mkdir -p ${REMOTE_DIR}
    sudo mkdir -p /var/log/${SERVICE_NAME}
    sudo chown ${REMOTE_USER}:${REMOTE_USER} /var/log/${SERVICE_NAME}
"

# Install Python 3.11 and Poetry if needed
echo "🐍 Installing Python 3.11 and Poetry if needed..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    # Check if Python 3.11 is installed
    if ! python3.11 --version &> /dev/null; then
        sudo apt update
        sudo apt install -y python3.11 python3.11-pip python3.11-venv
    fi
    
    # Install Poetry if not present
    if ! command -v poetry &> /dev/null; then
        curl -sSL https://install.python-poetry.org | python3.11 -
        export PATH=\"\$HOME/.local/bin:\$PATH\"
    fi
"

# Copy project files
echo "📤 Copying project files..."
rsync -av --exclude='.git' --exclude='__pycache__' --exclude='.pytest_cache' \
    --exclude='*.pyc' --exclude='.venv' --exclude='deploy/.env.template' \
    ./ ${REMOTE_USER}@${SERVER_IP}:${REMOTE_DIR}/

# Install dependencies
echo "📦 Installing dependencies..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    cd ${REMOTE_DIR}
    export PATH=\"\$HOME/.local/bin:\$PATH\"
    poetry install --without dev
"

# Copy and configure systemd service
echo "🔧 Configuring systemd service..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    sudo cp ${REMOTE_DIR}/deploy/${SERVICE_NAME}.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable ${SERVICE_NAME}
"

# Start/restart the service
echo "🚀 Starting service..."
ssh ${REMOTE_USER}@${SERVER_IP} "
    sudo systemctl restart ${SERVICE_NAME}
    sleep 3
    sudo systemctl status ${SERVICE_NAME}
"

echo "✅ Deployment completed successfully!"
echo "📊 Service status: ssh ${REMOTE_USER}@${SERVER_IP} 'sudo systemctl status ${SERVICE_NAME}'"
echo "📝 View logs: ssh ${REMOTE_USER}@${SERVER_IP} 'sudo journalctl -u ${SERVICE_NAME} -f'"
echo "🔄 Restart service: ssh ${REMOTE_USER}@${SERVER_IP} 'sudo systemctl restart ${SERVICE_NAME}'"