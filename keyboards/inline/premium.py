from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def upgrade_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⭐ Upgrade to Premium", callback_data="upgrade_premium")
        ]
    ])
