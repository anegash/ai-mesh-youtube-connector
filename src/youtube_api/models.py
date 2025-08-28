from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class YouTubeCredentials(BaseModel):
    api_key: str


class ChannelRequest(BaseModel):
    credentials: YouTubeCredentials
    channel_id: Optional[str] = None
    username: Optional[str] = None
    parts: List[str] = ["snippet", "statistics"]


class VideoRequest(BaseModel):
    credentials: YouTubeCredentials
    video_id: str
    parts: List[str] = ["snippet", "statistics"]


class SearchRequest(BaseModel):
    credentials: YouTubeCredentials
    query: str
    max_results: int = 10
    order: str = "relevance"
    published_after: Optional[datetime] = None
    published_before: Optional[datetime] = None
    channel_id: Optional[str] = None


class PlaylistRequest(BaseModel):
    credentials: YouTubeCredentials
    playlist_id: str
    max_results: int = 50


class CommentRequest(BaseModel):
    credentials: YouTubeCredentials
    video_id: str
    max_results: int = 100
    order: str = "time"


class YouTubeResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None