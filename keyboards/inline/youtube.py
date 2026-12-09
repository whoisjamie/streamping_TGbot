from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def confirm_subscription_kb(channel_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Confirm", callback_data=f"yt_add:{channel_id}"),
            InlineKeyboardButton(text="❌ Cancel", callback_data="cancel_add")
        ]
    ])
