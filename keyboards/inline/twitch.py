from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def confirm_twitch_subscription_kb(user_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Confirm", callback_data=f"tw_add:{user_id}"),
            InlineKeyboardButton(text="❌ Cancel", callback_data="cancel_add")
        ]
    ])
