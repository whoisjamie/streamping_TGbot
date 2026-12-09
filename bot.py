import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config.settings import settings
from database.db import init_db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    logger.info("Starting StreamPing Bot...")
    
    # Initialize Database
    await init_db()
    logger.info("Database initialized.")

    # Initialize Bot and Dispatcher
    bot = Bot(token=settings.BOT_TOKEN.get_secret_value())
    dp = Dispatcher(storage=MemoryStorage())

    from handlers.youtube.add import router as youtube_add_router
    from handlers.twitch.add import router as twitch_add_router
    from handlers.misc.start_help import router as misc_router
    from handlers.manage import router as manage_router
    from handlers.premium.upgrade import router as premium_router

    dp.include_router(misc_router)
    dp.include_router(youtube_add_router)
    dp.include_router(twitch_add_router)
    dp.include_router(manage_router)
    dp.include_router(premium_router)

    from scheduler import start_scheduler
    start_scheduler(bot)

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error occurred: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped!")
