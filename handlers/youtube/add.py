from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from states.youtube_states import AddYoutube
from services.youtube_api import YouTubeAPI
from keyboards.inline.youtube import confirm_subscription_kb
from services.subscription_service import SubscriptionService
from database.db import get_db_session
from config.settings import settings

router = Router()
youtube_api = YouTubeAPI()

@router.message(Command("add_youtube"))
async def cmd_add_youtube(message: types.Message, state: FSMContext):
    await message.answer("Please send the YouTube Channel URL, Handle (@name), or Username.")
    await state.set_state(AddYoutube.waiting_for_input)

@router.message(AddYoutube.waiting_for_input)
async def process_input(message: types.Message, state: FSMContext):
    input_str = message.text.strip()
    
    msg = await message.answer("🔍 Searching for channel...")
    
    channel_id, channel_title = await youtube_api.resolve_channel_id(input_str)
    
    if not channel_id:
        await msg.edit_text("❌ Could not find a YouTube channel with that input. Please try again.")
        return

    # Save to state
    await state.update_data(channel_id=channel_id, channel_title=channel_title)
    
    await msg.edit_text(
        f"Found channel: <b>{channel_title}</b>\nDo you want to subscribe?",
        reply_markup=confirm_subscription_kb(channel_id),
        parse_mode="HTML"
    )
    await state.set_state(AddYoutube.confirming_channel)

@router.callback_query(F.data.startswith("yt_add:"))
async def confirm_add(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    channel_id = data.get("channel_id")
    channel_title = data.get("channel_title")
    
    # Double check if state data matches callback (basic validation)
    if not channel_id or channel_id != callback.data.split(":")[1]:
         # Fallback if state is lost or mismatch, though less likely in this flow
         channel_id = callback.data.split(":")[1]
         # We might need to fetch title again if state is lost, but for now assume state is there
         if not channel_title:
             channel_id, channel_title = await youtube_api.get_channel_details(channel_id)

    async for session in get_db_session():
        service = SubscriptionService(session)
        success, message = await service.add_subscription(
            user_id=callback.from_user.id,
            platform="youtube",
            channel_id=channel_id,
            channel_name=channel_title
        )
        
        if success:
            await callback.message.edit_text(f"✅ Subscribed to <b>{channel_title}</b>!", parse_mode="HTML")
        elif message == "already_subscribed":
            await callback.message.edit_text(f"⚠️ You are already subscribed to <b>{channel_title}</b>.", parse_mode="HTML")
        elif message == "limit_reached":
             from keyboards.inline.premium import upgrade_kb
             await callback.message.edit_text(
                 f"⚠️ **Limit Reached**\n\nYou have reached the maximum of {settings.MAX_FREE_SUBSCRIPTIONS} subscriptions.\nUpgrade to Premium to add more!",
                 reply_markup=upgrade_kb(),
                 parse_mode="Markdown"
             )
        else:
            await callback.message.edit_text("❌ An error occurred.", parse_mode="HTML")
            
    await state.clear()
    await callback.answer()

@router.callback_query(F.data == "cancel_add")
async def cancel_add(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Operation cancelled.")
    await callback.answer()
