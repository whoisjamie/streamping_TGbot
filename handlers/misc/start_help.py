from aiogram import Router, types
from aiogram.filters import CommandStart, Command
from services.subscription_service import SubscriptionService
from database.db import get_db_session

router = Router()

@router.message(CommandStart())
async def cmd_start(message: types.Message):
    async for session in get_db_session():
        service = SubscriptionService(session)
        await service.get_or_create_user(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            full_name=message.from_user.full_name
        )
    
    await message.answer(
        "👋 Welcome to StreamPing Bot!\n\n"
        "I can notify you about new YouTube videos and Twitch streams.\n\n"
        "<b>Commands:</b>\n"
        "/add_youtube - Subscribe to a YouTube channel\n"
        "/add_twitch - Subscribe to a Twitch streamer\n"
        "/my_channels - List your subscriptions\n"
        "/help - Show this help message",
        parse_mode="HTML"
    )

@router.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(
        "<b>Available Commands:</b>\n\n"
        "🎥 <b>YouTube</b>\n"
        "/add_youtube - Add a channel by URL or Handle\n\n"
        "🎮 <b>Twitch</b>\n"
        "/add_twitch - Add a streamer by Username\n\n"
        "⚙️ <b>Management</b>\n"
        "/my_channels - View and manage subscriptions\n"
        "/remove - Unsubscribe (via menu)",
        parse_mode="HTML"
    )
