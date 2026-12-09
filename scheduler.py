from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from database.db import async_session_factory
from services.notification_service import NotificationService
import logging

logger = logging.getLogger(__name__)

async def run_checks(bot: Bot):
    async with async_session_factory() as session:
        service = NotificationService(session, bot)
        await service.check_youtube_updates()
        await service.check_twitch_updates()

def start_scheduler(bot: Bot):
    scheduler = AsyncIOScheduler()
    # Run every 10 minutes
    scheduler.add_job(run_checks, 'interval', minutes=10, args=[bot])
    scheduler.start()
    logger.info("Scheduler started.")
