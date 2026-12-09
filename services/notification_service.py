import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from aiogram import Bot
from database.models import NotificationLog, Subscription
from services.youtube_api import YouTubeAPI
from services.twitch_api import TwitchAPI
from services.subscription_service import SubscriptionService

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self, session: AsyncSession, bot: Bot):
        self.session = session
        self.bot = bot
        self.youtube_api = YouTubeAPI()
        self.twitch_api = TwitchAPI()
        self.sub_service = SubscriptionService(session)

    async def _is_notified(self, platform: str, channel_id: str, content_id: str) -> bool:
        stmt = select(NotificationLog).where(
            NotificationLog.platform == platform,
            NotificationLog.channel_id == channel_id,
            NotificationLog.content_id == content_id
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def _log_notification(self, platform: str, channel_id: str, content_id: str):
        log = NotificationLog(platform=platform, channel_id=channel_id, content_id=content_id)
        self.session.add(log)
        try:
            await self.session.commit()
        except IntegrityError:
            await self.session.rollback()

    async def check_youtube_updates(self):
        logger.info("Checking YouTube updates...")
        subs = await self.sub_service.get_all_subscriptions_by_platform("youtube")
        # Deduplicate channels to avoid checking same channel multiple times
        unique_channels = {sub.channel_id for sub in subs}
        
        for channel_id in unique_channels:
            try:
                video = await self.youtube_api.get_latest_video(channel_id)
                if not video:
                    continue
                
                video_id = video["video_id"]
                
                if await self._is_notified("youtube", channel_id, video_id):
                    continue
                
                # Notify all subscribers of this channel
                channel_subs = [s for s in subs if s.channel_id == channel_id]
                for sub in channel_subs:
                    try:
                        await self.bot.send_message(
                            chat_id=sub.user_id,
                            text=f"🎥 <b>New Video from {sub.channel_name}!</b>\n\n"
                                 f"<a href='https://youtu.be/{video_id}'>{video['title']}</a>",
                            parse_mode="HTML"
                        )
                    except Exception as e:
                        logger.error(f"Failed to send YT notification to {sub.user_id}: {e}")
                
                await self._log_notification("youtube", channel_id, video_id)
                
            except Exception as e:
                logger.error(f"Error checking YouTube channel {channel_id}: {e}")

    async def check_twitch_updates(self):
        logger.info("Checking Twitch updates...")
        subs = await self.sub_service.get_all_subscriptions_by_platform("twitch")
        unique_users = {sub.channel_id for sub in subs}
        
        for user_id in unique_users:
            try:
                stream = await self.twitch_api.get_stream_status(user_id)
                if not stream:
                    continue
                
                stream_id = stream["id"] # Stream ID changes per stream session
                
                if await self._is_notified("twitch", user_id, stream_id):
                    continue
                
                # Notify all subscribers
                channel_subs = [s for s in subs if s.channel_id == user_id]
                for sub in channel_subs:
                    try:
                        await self.bot.send_photo(
                            chat_id=sub.user_id,
                            photo=stream["thumbnail_url"],
                            caption=f"🎮 <b>{sub.channel_name} is LIVE!</b>\n\n"
                                    f"<b>{stream['title']}</b>\n"
                                    f"Playing: {stream['game_name']}\n\n"
                                    f"https://twitch.tv/{sub.channel_name}",
                            parse_mode="HTML"
                        )
                    except Exception as e:
                        logger.error(f"Failed to send Twitch notification to {sub.user_id}: {e}")
                
                await self._log_notification("twitch", user_id, stream_id)
                
            except Exception as e:
                logger.error(f"Error checking Twitch user {user_id}: {e}")
