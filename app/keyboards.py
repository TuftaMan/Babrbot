from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton

def question_keyboard():
    kb = InlineKeyboardBuilder()
    kb.add(InlineKeyboardButton(text='Задать вопрос', callback_data='question'))
    return kb.as_markup()

def another_question():
    kb = InlineKeyboardBuilder()
    kb.add(InlineKeyboardButton(text='Задать еще вопрос', callback_data='question'))
    return kb
