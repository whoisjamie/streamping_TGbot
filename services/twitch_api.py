import logging
from twitchAPI.twitch import Twitch
from twitchAPI.helper import first
from config.settings import settings

logger = logging.getLogger(__name__)

class TwitchAPI:
    def __init__(self):
        self.client_id = settings.TWITCH_CLIENT_ID.get_secret_value()
        self.client_secret = settings.TWITCH_CLIENT_SECRET.get_secret_value()
        self._twitch = None

    async def get_client(self):
        if not self._twitch:
            self._twitch = await Twitch(self.client_id, self.client_secret)
        return self._twitch

    async def resolve_user(self, username: str) -> tuple[str | None, str | None]:
        """
        Returns (user_id, display_name)
        """
        client = await self.get_client()
        try:
            user = await first(client.get_users(logins=[username]))
            if user:
                return user.id, user.display_name
        except Exception as e:
            logger.error(f"Twitch API Error: {e}")
        return None, None

    async def get_stream_status(self, user_id: str):
        """
        Returns stream info if live, else None
        """
        client = await self.get_client()
        try:
            stream = await first(client.get_streams(user_id=[user_id]))
            if stream:
                return {
                    "id": stream.id,
                    "title": stream.title,
                    "game_name": stream.game_name,
                    "started_at": str(stream.started_at),
                    "thumbnail_url": stream.thumbnail_url.replace("{width}", "1280").replace("{height}", "720")
                }
        except Exception as e:
            logger.error(f"Twitch API Error: {e}")
        return None
