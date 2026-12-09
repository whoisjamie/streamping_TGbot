from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.types import LabeledPrice, PreCheckoutQuery
from config.settings import settings
from database.db import get_db_session
from services.subscription_service import SubscriptionService
from keyboards.inline.premium import upgrade_kb
import logging

router = Router()
logger = logging.getLogger(__name__)

@router.message(Command("premium"))
async def cmd_premium(message: types.Message):
    async for session in get_db_session():
        service = SubscriptionService(session)
        user = await service.get_or_create_user(message.from_user.id)
        
        if user.is_premium:
            await message.answer("🌟 You are already a **Premium** user! Enjoy unlimited subscriptions.", parse_mode="Markdown")
        else:
            await message.answer(
                "You are currently on the **Free** plan.\n"
                f"Limit: {settings.MAX_FREE_SUBSCRIPTIONS} subscriptions.\n\n"
                "Upgrade to **Premium** for unlimited access!",
                reply_markup=upgrade_kb(),
                parse_mode="Markdown"
            )

@router.callback_query(F.data == "upgrade_premium")
async def process_upgrade(callback: types.CallbackQuery):
    if not settings.PAYMENT_PROVIDER_TOKEN:
        await callback.answer("Payments are not configured yet.", show_alert=True)
        return

    await callback.message.answer_invoice(
        title="StreamPing Premium",
        description="Unlock unlimited subscriptions and faster alerts!",
        payload="premium_upgrade_payload",
        provider_token=settings.PAYMENT_PROVIDER_TOKEN.get_secret_value(),
        currency="USD",
        prices=[LabeledPrice(label="Lifetime Access", amount=500)], # $5.00
        start_parameter="premium-upgrade"
    )
    await callback.answer()

@router.pre_checkout_query()
async def process_pre_checkout_query(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)

@router.message(F.successful_payment)
async def process_successful_payment(message: types.Message):
    async for session in get_db_session():
        service = SubscriptionService(session)
        user = await service.get_or_create_user(message.from_user.id)
        
        user.is_premium = True
        await session.commit()
    
    await message.answer(
        "🎉 **Payment Successful!**\n\n"
        "You have been upgraded to Premium. Enjoy unlimited subscriptions!",
        parse_mode="Markdown"
    )
