# YouTube API Connector Deployment

## Quick Reference

### Initial Server Setup
```bash
./server-setup.sh <server-ip>
```

### Deploy Service
```bash
./deploy.sh production <server-ip>
```

### Service Management
```bash
# Check status
ssh ubuntu@<server> 'sudo systemctl status youtube-api'

# View logs
ssh ubuntu@<server> 'sudo journalctl -u youtube-api -f'

# Restart service
ssh ubuntu@<server> 'sudo systemctl restart youtube-api'
```

### Environment Configuration

Create `/home/ubuntu/youtube-api/.env` on the server:
```bash
MESH_BEARER_SECRET=your_actual_secret_here
```

**Security**: Only `MESH_BEARER_SECRET` should be stored on the server. YouTube API keys are passed per-request from clients.