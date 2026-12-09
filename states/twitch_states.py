from aiogram.fsm.state import State, StatesGroup

class AddTwitch(StatesGroup):
    waiting_for_input = State()
    confirming_channel = State()
