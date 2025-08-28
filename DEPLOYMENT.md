# YouTube API Connector - Deployment Guide

## Overview

This connector provides access to YouTube Data API v3 functionality through a FastAPI service. It follows the AI Mesh deployment pattern with per-request credential handling.

## Architecture

- **Framework**: FastAPI with Python 3.11
- **Authentication**: Bearer token (MESH_BEARER_SECRET)
- **Credentials**: YouTube API keys passed per-request
- **Deployment**: Ubuntu EC2 with systemd service management

## API Endpoints

All endpoints require Bearer authentication and accept YouTube API credentials in the request body.

### 1. Channel Information
```http
POST /channel
Authorization: Bearer <MESH_BEARER_SECRET>
Content-Type: application/json

{
  "credentials": {
    "api_key": "your_youtube_api_key"
  },
  "channel_id": "UCxxxxxx",  // Optional: Use channel_id OR username
  "username": "channelname", // Optional: Use channel_id OR username
  "parts": ["snippet", "statistics"]
}
```

### 2. Video Information
```http
POST /video
Authorization: Bearer <MESH_BEARER_SECRET>
Content-Type: application/json

{
  "credentials": {
    "api_key": "your_youtube_api_key"
  },
  "video_id": "dQw4w9WgXcQ",
  "parts": ["snippet", "statistics"]
}
```

### 3. Search Videos
```http
POST /search
Authorization: Bearer <MESH_BEARER_SECRET>
Content-Type: application/json

{
  "credentials": {
    "api_key": "your_youtube_api_key"
  },
  "query": "python tutorial",
  "max_results": 10,
  "order": "relevance",
  "published_after": "2023-01-01T00:00:00Z",  // Optional
  "published_before": "2023-12-31T23:59:59Z", // Optional
  "channel_id": "UCxxxxxx"  // Optional
}
```

### 4. Playlist Items
```http
POST /playlist
Authorization: Bearer <MESH_BEARER_SECRET>
Content-Type: application/json

{
  "credentials": {
    "api_key": "your_youtube_api_key"
  },
  "playlist_id": "PLxxxxxx",
  "max_results": 50
}
```

### 5. Video Comments
```http
POST /comments
Authorization: Bearer <MESH_BEARER_SECRET>
Content-Type: application/json

{
  "credentials": {
    "api_key": "your_youtube_api_key"
  },
  "video_id": "dQw4w9WgXcQ",
  "max_results": 100,
  "order": "time"
}
```

## Deployment Steps

### 1. Initial Server Setup
```bash
# Run once per server
./deploy/server-setup.sh ec2-35-173-103-83.compute-1.amazonaws.com
```

### 2. Configure Server Environment
```bash
# SSH into server
ssh ubuntu@ec2-35-173-103-83.compute-1.amazonaws.com

# Create .env file with server secrets
nano /home/ubuntu/youtube-api/.env
```

Add to `.env`:
```env
MESH_BEARER_SECRET=your_actual_mesh_secret_here
```

Secure the file:
```bash
chmod 600 /home/ubuntu/youtube-api/.env
```

### 3. Deploy the Service
```bash
# From local development machine
./deploy/deploy.sh production ec2-35-173-103-83.compute-1.amazonaws.com
```

## Service Management

### Check Service Status
```bash
ssh ubuntu@server 'sudo systemctl status youtube-api'
```

### View Logs
```bash
ssh ubuntu@server 'sudo journalctl -u youtube-api -f'
```

### Restart Service
```bash
ssh ubuntu@server 'sudo systemctl restart youtube-api'
```

### Log Files
- stdout: `/var/log/youtube-api/stdout.log`
- stderr: `/var/log/youtube-api/stderr.log`

## Security Considerations

### Server-Side Credentials
Only store system-level credentials on the server:
- `MESH_BEARER_SECRET`: Required for AI Mesh authentication

### Per-Request Credentials
YouTube API keys are provided by clients in each request:
- No user YouTube API keys stored on server
- Each request includes fresh credentials
- Credentials validated on each API call

### Example API Key Setup
Users need to:
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable YouTube Data API v3
3. Create API key credentials
4. Pass API key in each request to connector

## Development

### Local Setup
```bash
make install  # Install dependencies
make dev      # Run development server
make test     # Run tests
make lint     # Check code quality
make format   # Format code
```

### Testing
```bash
# Run all tests
poetry run pytest

# Test specific endpoint locally
curl -X POST "http://localhost:8000/channel" \
  -H "Authorization: Bearer your-test-secret" \
  -H "Content-Type: application/json" \
  -d '{
    "credentials": {"api_key": "your-youtube-api-key"},
    "channel_id": "UCxxxxxx"
  }'
```

## Troubleshooting

### Common Issues

1. **Service fails to start**
   - Check logs: `sudo journalctl -u youtube-api -f`
   - Verify .env file exists and has correct permissions
   - Ensure Python 3.11 and Poetry are installed

2. **Authentication errors**
   - Verify MESH_BEARER_SECRET in .env file
   - Check Bearer token in request headers

3. **YouTube API errors**
   - Verify API key is valid and has quota
   - Check YouTube Data API v3 is enabled in Google Cloud Console
   - Review API usage limits

### Log Analysis
```bash
# Check service status
sudo systemctl status youtube-api

# View recent logs
sudo journalctl -u youtube-api --since "1 hour ago"

# Follow logs in real-time
sudo journalctl -u youtube-api -f
```