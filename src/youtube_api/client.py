from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging

from .models import YouTubeCredentials

logger = logging.getLogger(__name__)


class YouTubeClient:
    def __init__(self, credentials: YouTubeCredentials):
        self.api_key = credentials.api_key
        self.youtube = build("youtube", "v3", developerKey=self.api_key)

    def get_channel(self, channel_id: Optional[str] = None, username: Optional[str] = None, parts: List[str] = None) -> Dict[str, Any]:
        try:
            if parts is None:
                parts = ["snippet", "statistics"]
            
            request_params = {"part": ",".join(parts)}
            
            if channel_id:
                request_params["id"] = channel_id
            elif username:
                request_params["forUsername"] = username
            else:
                raise ValueError("Either channel_id or username must be provided")

            request = self.youtube.channels().list(**request_params)
            response = request.execute()
            
            return {"success": True, "data": response}
            
        except HttpError as e:
            logger.error(f"YouTube API error: {e}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return {"success": False, "error": str(e)}

    def get_video(self, video_id: str, parts: List[str] = None) -> Dict[str, Any]:
        try:
            if parts is None:
                parts = ["snippet", "statistics"]
                
            request = self.youtube.videos().list(
                part=",".join(parts),
                id=video_id
            )
            response = request.execute()
            
            return {"success": True, "data": response}
            
        except HttpError as e:
            logger.error(f"YouTube API error: {e}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return {"success": False, "error": str(e)}

    def search_videos(self, query: str, max_results: int = 10, order: str = "relevance", 
                     published_after: Optional[datetime] = None, published_before: Optional[datetime] = None,
                     channel_id: Optional[str] = None) -> Dict[str, Any]:
        try:
            request_params = {
                "part": "snippet",
                "q": query,
                "maxResults": max_results,
                "order": order,
                "type": "video"
            }
            
            if published_after:
                request_params["publishedAfter"] = published_after.isoformat() + "Z"
            if published_before:
                request_params["publishedBefore"] = published_before.isoformat() + "Z"
            if channel_id:
                request_params["channelId"] = channel_id
                
            request = self.youtube.search().list(**request_params)
            response = request.execute()
            
            return {"success": True, "data": response}
            
        except HttpError as e:
            logger.error(f"YouTube API error: {e}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return {"success": False, "error": str(e)}

    def get_playlist_items(self, playlist_id: str, max_results: int = 50) -> Dict[str, Any]:
        try:
            request = self.youtube.playlistItems().list(
                part="snippet",
                playlistId=playlist_id,
                maxResults=max_results
            )
            response = request.execute()
            
            return {"success": True, "data": response}
            
        except HttpError as e:
            logger.error(f"YouTube API error: {e}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return {"success": False, "error": str(e)}

    def get_video_comments(self, video_id: str, max_results: int = 100, order: str = "time") -> Dict[str, Any]:
        try:
            request = self.youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=max_results,
                order=order
            )
            response = request.execute()
            
            return {"success": True, "data": response}
            
        except HttpError as e:
            logger.error(f"YouTube API error: {e}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return {"success": False, "error": str(e)}