from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
import logging
from dotenv import load_dotenv

from .models import (
    ChannelRequest, VideoRequest, SearchRequest, PlaylistRequest,
    CommentRequest, YouTubeResponse
)
from .client import YouTubeClient

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="YouTube API Connector",
    description="AI Mesh connector for YouTube Data API v3",
    version="0.1.0"
)

security = HTTPBearer()

MESH_BEARER_SECRET = os.getenv("MESH_BEARER_SECRET")

if not MESH_BEARER_SECRET:
    logger.error("MESH_BEARER_SECRET environment variable is not set")
    raise RuntimeError("MESH_BEARER_SECRET environment variable is required")


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> None:
    if credentials.credentials != MESH_BEARER_SECRET:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


@app.get("/")
async def health_check():
    return {"status": "healthy", "service": "youtube-api"}


@app.post("/channel", response_model=YouTubeResponse)
async def get_channel(request: ChannelRequest, _: None = Depends(verify_token)):
    try:
        client = YouTubeClient(request.credentials)
        result = client.get_channel(
            channel_id=request.channel_id,
            username=request.username,
            parts=request.parts
        )
        
        if result["success"]:
            return YouTubeResponse(success=True, data=result["data"])
        else:
            return YouTubeResponse(success=False, error=result["error"])
            
    except Exception as e:
        logger.error(f"Error in get_channel: {e}")
        return YouTubeResponse(success=False, error=str(e))


@app.post("/video", response_model=YouTubeResponse)
async def get_video(request: VideoRequest, _: None = Depends(verify_token)):
    try:
        client = YouTubeClient(request.credentials)
        result = client.get_video(video_id=request.video_id, parts=request.parts)
        
        if result["success"]:
            return YouTubeResponse(success=True, data=result["data"])
        else:
            return YouTubeResponse(success=False, error=result["error"])
            
    except Exception as e:
        logger.error(f"Error in get_video: {e}")
        return YouTubeResponse(success=False, error=str(e))


@app.post("/search", response_model=YouTubeResponse)
async def search_videos(request: SearchRequest, _: None = Depends(verify_token)):
    try:
        client = YouTubeClient(request.credentials)
        result = client.search_videos(
            query=request.query,
            max_results=request.max_results,
            order=request.order,
            published_after=request.published_after,
            published_before=request.published_before,
            channel_id=request.channel_id
        )
        
        if result["success"]:
            return YouTubeResponse(success=True, data=result["data"])
        else:
            return YouTubeResponse(success=False, error=result["error"])
            
    except Exception as e:
        logger.error(f"Error in search_videos: {e}")
        return YouTubeResponse(success=False, error=str(e))


@app.post("/playlist", response_model=YouTubeResponse)
async def get_playlist_items(request: PlaylistRequest, _: None = Depends(verify_token)):
    try:
        client = YouTubeClient(request.credentials)
        result = client.get_playlist_items(
            playlist_id=request.playlist_id,
            max_results=request.max_results
        )
        
        if result["success"]:
            return YouTubeResponse(success=True, data=result["data"])
        else:
            return YouTubeResponse(success=False, error=result["error"])
            
    except Exception as e:
        logger.error(f"Error in get_playlist_items: {e}")
        return YouTubeResponse(success=False, error=str(e))


@app.post("/comments", response_model=YouTubeResponse)
async def get_video_comments(request: CommentRequest, _: None = Depends(verify_token)):
    try:
        client = YouTubeClient(request.credentials)
        result = client.get_video_comments(
            video_id=request.video_id,
            max_results=request.max_results,
            order=request.order
        )
        
        if result["success"]:
            return YouTubeResponse(success=True, data=result["data"])
        else:
            return YouTubeResponse(success=False, error=result["error"])
            
    except Exception as e:
        logger.error(f"Error in get_video_comments: {e}")
        return YouTubeResponse(success=False, error=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)