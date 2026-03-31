import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from parser_logic import parse_meat_list
from dotenv import load_dotenv

# Включаем логирование, чтобы видеть ошибки
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Загружаем переменные окружения из .env
load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    logger.error("BOT_TOKEN не найден в переменном окружении!")
    exit(1)

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Привет! Пришли мне список мяса с ценами RM.")

# Этот блок должен быть НИЖЕ, чем команда start
@dp.message()
async def handle_meat_text(message: types.Message):
    logger.info(f"Получено сообщение: {message.text}")
    if "RM" in message.text:
        # Тут вызываем парсер
        results = parse_meat_list(message.text)
        if results:
            response = "Вот что я нашел:\n"
            for item in results:
                response += f"- {item['name']}: {item['price']} RM (ср. вес {item['avg_weight']} кг)\n"
            await message.answer(response)
        else:
            items = parse_meat_list(message.text)
        
        print(f"Результат парсинга: {items}") # ЭТО ПОМОЖЕТ НАМ УВИДЕТЬ ОШИБКУ В ТЕРМИНАЛЕ

        if not items:
            await message.answer("Вижу RM, но формат списка пока не понятен. Попробую еще раз!")
            return
    else:
        await message.answer("Я понимаю только сообщения с ценами (RM).")

async def main():
    logger.info("Запуск бота...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен")