from aiogram import Router, F, types
from aiogram.filters import Command
from services.subscription_service import SubscriptionService
from database.db import get_db_session
from keyboards.inline.subscription import subscription_list_kb

router = Router()

@router.message(Command("my_channels"))
async def cmd_my_channels(message: types.Message):
    async for session in get_db_session():
        service = SubscriptionService(session)
        subs = await service.get_user_subscriptions(message.from_user.id)
        
        await message.answer(
            f"You have <b>{len(subs)}</b> subscriptions:",
            reply_markup=subscription_list_kb(subs),
            parse_mode="HTML"
        )

@router.callback_query(F.data.startswith("sub_remove:"))
async def remove_subscription(callback: types.CallbackQuery):
    sub_id = int(callback.data.split(":")[1])
    
    async for session in get_db_session():
        service = SubscriptionService(session)
        success = await service.remove_subscription(callback.from_user.id, sub_id)
        
        if success:
            await callback.answer("Subscription removed!")
            # Refresh list
            subs = await service.get_user_subscriptions(callback.from_user.id)
            await callback.message.edit_reply_markup(reply_markup=subscription_list_kb(subs))
        else:
            await callback.answer("Could not remove subscription.", show_alert=True)
