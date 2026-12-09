from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from states.twitch_states import AddTwitch
from services.twitch_api import TwitchAPI
from keyboards.inline.twitch import confirm_twitch_subscription_kb
from services.subscription_service import SubscriptionService
from database.db import get_db_session

router = Router()
twitch_api = TwitchAPI()

@router.message(Command("add_twitch"))
async def cmd_add_twitch(message: types.Message, state: FSMContext):
    await message.answer("Please send the Twitch Username.")
    await state.set_state(AddTwitch.waiting_for_input)

@router.message(AddTwitch.waiting_for_input)
async def process_input(message: types.Message, state: FSMContext):
    input_str = message.text.strip()
    # Basic cleanup if they sent a URL
    if "twitch.tv/" in input_str:
        input_str = input_str.split("twitch.tv/")[1].split("/")[0]
    
    msg = await message.answer("🔍 Searching for streamer...")
    
    user_id, display_name = await twitch_api.resolve_user(input_str)
    
    if not user_id:
        await msg.edit_text("❌ Could not find a Twitch user with that name. Please try again.")
        return

    # Save to state
    await state.update_data(user_id=user_id, display_name=display_name)
    
    await msg.edit_text(
        f"Found streamer: <b>{display_name}</b>\nDo you want to subscribe?",
        reply_markup=confirm_twitch_subscription_kb(user_id),
        parse_mode="HTML"
    )
    await state.set_state(AddTwitch.confirming_channel)

@router.callback_query(F.data.startswith("tw_add:"))
async def confirm_add(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_id = data.get("user_id")
    display_name = data.get("display_name")
    
    if not user_id or user_id != callback.data.split(":")[1]:
         user_id = callback.data.split(":")[1]
         # Fallback fetch if needed, but skipping for brevity as state should be there

    async for session in get_db_session():
        service = SubscriptionService(session)
        success, message = await service.add_subscription(
            user_id=callback.from_user.id,
            platform="twitch",
            channel_id=user_id,
            channel_name=display_name or "Unknown" # Should have display_name from state
        )
        
        if success:
            await callback.message.edit_text(f"✅ Subscribed to <b>{display_name}</b>!", parse_mode="HTML")
        elif message == "already_subscribed":
            await callback.message.edit_text(f"⚠️ You are already subscribed to <b>{display_name}</b>.", parse_mode="HTML")
        elif message == "limit_reached":
             from keyboards.inline.premium import upgrade_kb
             from config.settings import settings
             await callback.message.edit_text(
                 f"⚠️ **Limit Reached**\n\nYou have reached the maximum of {settings.MAX_FREE_SUBSCRIPTIONS} subscriptions.\nUpgrade to Premium to add more!",
                 reply_markup=upgrade_kb(),
                 parse_mode="Markdown"
             )
        else:
            await callback.message.edit_text("❌ An error occurred.", parse_mode="HTML")
            
    await state.clear()
    await callback.answer()
