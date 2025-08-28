# AI Mesh Connector Services

## Context
We're building microservice connectors for the AI Mesh platform. Each connector integrates with different third-party services (Google Ads, Facebook, Reddit, Twitter, LinkedIn, Instagram, Mixpanel, etc.).

## Deployment Pattern

### Target Environment
- **Server**: Ubuntu EC2 instances (e.g., `ec2-35-173-103-83.compute-1.amazonaws.com`)
- **User**: ubuntu
- **Service Management**: systemd with auto-restart
- **Python**: 3.11+ with Poetry
- **Framework**: FastAPI

### Deployment Structure Required
```
{connector-name}/
├── deploy/
│   ├── .env.template            # Template only, NO SECRETS
│   ├── {connector}.service      # Systemd service file
│   ├── deploy.sh               # Deployment script
│   ├── server-setup.sh         # One-time server setup
│   └── README.md               # Quick reference
├── src/{connector_name}/        # Application code
├── tests/                       # Test suite
├── DEPLOYMENT.md               # Detailed deployment docs
├── pyproject.toml              # Poetry configuration
└── Makefile                    # Dev commands
```

### Key Requirements

1. **Security & Credentials**: 
   - `MESH_BEARER_SECRET` must ONLY exist on the server, never in local files
   - **All other service credentials** (API keys, tokens, client secrets, etc.) should be passed through API requests - NOT stored on server
   - End users access connectors through the AI Mesh and provide their own credentials per request
   - Only system-level credentials that apply to all users may be stored on server (e.g., developer tokens)
   - Use Bearer token authentication for all endpoints

2. **Deployment Script** (`deploy/deploy.sh`):
   - Creates remote directories with proper permissions
   - Backs up existing deployments
   - Installs Python 3.11 and Poetry if needed
   - Uses `poetry install --without dev`
   - Configures and starts systemd service

3. **Systemd Service** (`deploy/{connector}.service`):
   - WorkingDirectory: `/home/ubuntu/{connector-name}`
   - ExecStart: `/home/ubuntu/.local/bin/poetry run uvicorn src.{connector_name}.app:app --host 0.0.0.0 --port 8000`
   - Auto-restart on failure
   - Logs to `/var/log/{connector-name}/`

4. **Server Setup**:
   ```bash
   # One-time on new server
   ssh ubuntu@{server}
   # Create .env with minimal server-side secrets only
   nano /home/ubuntu/{connector-name}/.env
   # Add only: 
   # MESH_BEARER_SECRET=actual_secret_here
   # Any system-level service credentials (if applicable)
   chmod 600 /home/ubuntu/{connector-name}/.env
   ```

5. **Deployment Command**:
   ```bash
   ./deploy/deploy.sh production {server-ip}
   ```

### Service Management Commands
```bash
# Check status
ssh ubuntu@{server} 'sudo systemctl status {connector-name}'

# View logs
ssh ubuntu@{server} 'sudo journalctl -u {connector-name} -f'

# Restart
ssh ubuntu@{server} 'sudo systemctl restart {connector-name}'
```

## Creating New Connectors

When asked to create a new connector (e.g., reddit-connector, mixpanel-connector):
1. Follow the same deployment pattern as established connectors
2. Use best practices for the project structure
3. **Design API to accept user credentials per request** - don't store user credentials on server
4. Implement service-specific API integration
5. Ensure all deployment scripts follow the patterns above
6. Document in DEPLOYMENT.md with per-request credential examples

## Per-Request Credential Pattern

All connectors should implement this pattern:

### API Design:
- POST endpoints that accept credentials in request body
- Credential models (e.g., `ServiceCredentials` class)
- Request models that include both data parameters and credentials
- Dynamic client creation per request using provided credentials

### Example Request Structure:
```json
{
  "customer_id": "12345",
  "credentials": {
    "client_id": "user_client_id",
    "client_secret": "user_client_secret",
    "refresh_token": "user_refresh_token"
  },
  "start_date": "2023-01-01",
  "end_date": "2023-01-31"
}
```

### Server-Side Credentials (Minimal):
```env
# Only system-level secrets on server
MESH_BEARER_SECRET=xxx
SERVICE_DEVELOPER_TOKEN=xxx  # If applicable (e.g., Google Ads)
```

## Important Notes
- Each connector is a standalone service
- All connectors authenticate with AI Mesh using MESH_BEARER_SECRET
- **User credentials are passed per-request** - connectors should accept credentials in request bodies/headers
- Only store system-level credentials on server (developer tokens, etc.) - never user-specific credentials
- Deployment automation is critical - everything should work with `./deploy/deploy.sh`
- Minimal server secrets are managed manually for security

---
*Reference existing connector implementations (facebook-connector, google-ads-connector, etc.) for established patterns.*