import aiohttp
import logging
from config.settings import settings
from urllib.parse import urlparse, parse_qs

logger = logging.getLogger(__name__)

class YouTubeAPI:
    BASE_URL = "https://www.googleapis.com/youtube/v3"

    def __init__(self):
        self.api_key = settings.YOUTUBE_API_KEY.get_secret_value()

    async def _request(self, endpoint: str, params: dict):
        params["key"] = self.api_key
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.BASE_URL}/{endpoint}", params=params) as resp:
                if resp.status != 200:
                    logger.error(f"YouTube API Error: {resp.status} - {await resp.text()}")
                    return None
                return await resp.json()

    async def resolve_channel_id(self, input_str: str) -> tuple[str | None, str | None]:
        """
        Resolves a channel ID and title from a URL or username/handle.
        Returns (channel_id, channel_title) or (None, None).
        """
        # 1. Try to parse as URL
        if "youtube.com" in input_str or "youtu.be" in input_str:
            parsed = urlparse(input_str)
            if "/channel/" in parsed.path:
                channel_id = parsed.path.split("/channel/")[1].split("/")[0]
                return await self.get_channel_details(channel_id)
            elif "/user/" in parsed.path:
                username = parsed.path.split("/user/")[1].split("/")[0]
                return await self._search_channel(username, type="channel")
            elif "/@" in parsed.path:
                handle = parsed.path.split("/@")[1].split("/")[0]
                return await self._search_channel(handle, type="channel") # Search handles
            elif "v=" in parsed.query: # Video URL
                video_id = parse_qs(parsed.query)["v"][0]
                return await self._get_channel_from_video(video_id)
        
        # 2. Treat as handle or search query
        return await self._search_channel(input_str)

    async def get_channel_details(self, channel_id: str) -> tuple[str | None, str | None]:
        data = await self._request("channels", {"part": "snippet", "id": channel_id})
        if not data or "items" not in data or not data["items"]:
            return None, None
        
        item = data["items"][0]
        return item["id"], item["snippet"]["title"]

    async def _search_channel(self, query: str, type: str = "channel") -> tuple[str | None, str | None]:
        data = await self._request("search", {"part": "snippet", "q": query, "type": type, "maxResults": 1})
        if not data or "items" not in data or not data["items"]:
            return None, None
        
        item = data["items"][0]
        return item["snippet"]["channelId"], item["snippet"]["channelTitle"]

    async def _get_channel_from_video(self, video_id: str) -> tuple[str | None, str | None]:
        data = await self._request("videos", {"part": "snippet", "id": video_id})
        if not data or "items" not in data or not data["items"]:
            return None, None
        
        item = data["items"][0]
        return item["snippet"]["channelId"], item["snippet"]["channelTitle"]

    async def get_latest_video(self, channel_id: str):
        # Get uploads playlist ID
        data = await self._request("channels", {"part": "contentDetails", "id": channel_id})
        if not data or "items" not in data:
            return None
        
        uploads_playlist = data["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        
        # Get latest item from playlist
        playlist_data = await self._request("playlistItems", {"part": "snippet", "playlistId": uploads_playlist, "maxResults": 1})
        if not playlist_data or "items" not in playlist_data or not playlist_data["items"]:
            return None
            
        item = playlist_data["items"][0]["snippet"]
        return {
            "video_id": item["resourceId"]["videoId"],
            "title": item["title"],
            "published_at": item["publishedAt"],
            "thumbnail": item["thumbnails"]["high"]["url"] if "high" in item["thumbnails"] else item["thumbnails"]["default"]["url"]
        }
