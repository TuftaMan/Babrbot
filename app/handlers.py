from aiogram.types import Message, CallbackQuery
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from app.keyboards import question_keyboard, another_question
from app.states import Question
from gpt.functions import ask

router = Router()

# Хэндлер на команду /start
@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Привет! Я бот-путеводитель по городу Иркутск.\nМогу помочь с выбором места.", reply_markup=question_keyboard().as_markup())

@router.message(Command('help'))
async def cmd_help(message: Message):
  await message.answer(f'Бот-Гид по Иркутску\nСодержит информацию о заведениях, достопримечательностях и интересных фактах города Иркутска\n')
  await message.answer(f'База знаний находится в разработке и доработке, на данный момент доступна в качестве тестовой версии.\nБаза знаний содержит - 113 строчек данных')
  await message.answer(f'Для начала работы бота необходимо отправить команду "/start" и нажать на кнопку "Задать вопрос", затем написать инттересующий вопрос в сообщение боту\n\nПример:\n\nВопрос: \nПосоветуй два заведения где можно пообедать в Иркутске?\nОтвет:\nЯ могу порекомендовать следующие заведения для обеда в Иркутске:\n1. **Партизан** — Сибирская кухня, большие порции, уютный интерьер, детская игровая комната, меню завтраков и сезонные предложения. (Адрес: ул. Седова, 8, Время работы: 12:00–24:00)\n2. **Ресторация купца Немчинова** — Старинный особняк, русская купеческая кухня, сибирские рецепты, напитки собственного производства, банкетные залы. (Адрес: пер. Богданова, 8, Время работы: 12:00–24:00)', parse_mode='Markdown')

@router.callback_query(F.data=='question')
async def cmd_question(callback: CallbackQuery, state: FSMContext):
    await callback.answer('')
    await callback.message.answer('Пожайлуйста, введите ваш вопрос:')
    await state.set_state(Question.user_qst)

@router.message(Question.user_qst)
async def cmd_set_question(message: Message, state: FSMContext):
    await state.update_data(user_qst=message.text)
    data = await state.get_data()
    user_question = data['user_qst']
    print(user_question)
    answer = await ask(user_question)
    print(answer)
    await message.answer(answer, parse_mode='Markdown', reply_markup=another_question().as_markup())
    await state.clear()