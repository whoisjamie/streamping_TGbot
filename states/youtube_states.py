from aiogram.fsm.state import State, StatesGroup

class AddYoutube(StatesGroup):
    waiting_for_input = State()
    confirming_channel = State()
