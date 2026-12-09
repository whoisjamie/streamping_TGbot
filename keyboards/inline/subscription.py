from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database.models import Subscription

def subscription_list_kb(subscriptions: list[Subscription]) -> InlineKeyboardMarkup:
    keyboard = []
    for sub in subscriptions:
        icon = "🎥" if sub.platform == "youtube" else "🎮"
        keyboard.append([
            InlineKeyboardButton(
                text=f"{icon} {sub.channel_name}", 
                callback_data=f"noop" # Just for display for now, or could link to channel
            ),
            InlineKeyboardButton(
                text="❌ Remove", 
                callback_data=f"sub_remove:{sub.id}"
            )
        ])
    
    if not subscriptions:
        keyboard.append([InlineKeyboardButton(text="No subscriptions yet", callback_data="noop")])
        
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
