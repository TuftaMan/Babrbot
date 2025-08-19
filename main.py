import os
import asyncio
from aiogram import Dispatcher, Bot
from dotenv import load_dotenv

from app.handlers import router


async def main():
    load_dotenv()
    dp = Dispatcher()
    bot = Bot(token=os.getenv('TG_BOT'))
    dp.startup.register(startup)
    # await on_autopost_bot(bot) #функция включения автопостинга, выключена
    dp.shutdown.register(shutdown)
    dp.include_router(router)
    await dp.start_polling(bot)

async def startup(dispatcher: Dispatcher):
    print('Бот запущен')

async def shutdown(dispatcher: Dispatcher):
    print('Бот остановлен')

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass