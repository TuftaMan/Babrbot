from aiogram.fsm.state import State, StatesGroup

class Question(StatesGroup):
    user_qst = State()