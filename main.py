import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from parser_logic import parse_meat_list
from dotenv import load_dotenv

# Включаем логирование, чтобы видеть ошибки
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Загружаем переменные окружения из .env
load_dotenv()
# Наша временная база данных (очистится при перезагрузке бота)
orders = []

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    logger.error("BOT_TOKEN не найден в переменном окружении!")
    exit(1)

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Привет! Пришли мне список мяса с ценами RM.")

@dp.message()
async def handle_meat_text(message: types.Message):
    if "RM" in message.text:
        items = parse_meat_list(message.text)
        
        if not items:
            await message.answer("Не удалось распознать список. Проверь формат!")
            return

        for item in items:
            # Создаем клавиатуру для каждой позиции мяса
            builder = InlineKeyboardBuilder()
            
            # Добавляем кнопки с весом
            # callback_data — это "секретный код", который придет боту при нажатии
            builder.button(text="0.5 кг", callback_data=f"buy_{item['name']}_0.5")
            builder.button(text="1.0 кг", callback_data=f"buy_{item['name']}_1.0")
            builder.button(text="Весь кусок", callback_data=f"buy_{item['name']}_all")
            
            # Делаем так, чтобы кнопки шли в один ряд
            builder.adjust(3) 

            caption = (
                f"🥩 **{item['name']}**\n"
                f"💰 Цена: {item['price']} RM/кг\n"
                f"⚖️ Ср. вес: {item['avg_weight']} кг"
            )
            
            await message.answer(caption, reply_markup=builder.as_markup(), parse_mode="Markdown")
    else:
        await message.answer("Пришли список мяса с ценами RM!")

@dp.callback_query(lambda c: c.data.startswith('buy_'))
async def process_callback_buy(callback_query: types.CallbackQuery):
    # Убираем "префикс" и получаем данные: мясо и вес
    # data format: buy_{item_name}_{weight}
    _, name, weight = callback_query.data.split('_')
    
    response_text = f"✅ Ты выбрал: {name}\n⚖️ Вес: {weight} кг\n\n(Здесь могла бы быть логика подтверждения заказа)"
    
    # Показываем уведомление (всплывающее сверху)
    await callback_query.answer(f"Выбрано: {name}")
    
    # Или редактируем сообщение/отправляем новое
    await callback_query.message.answer(response_text)
@dp.callback_query(lambda c: c.data.startswith('buy_'))
async def process_callback_buy(callback_query: types.CallbackQuery):
    # Разрезаем нашу секретную строку "buy_Название_Вес"
    # Например: "buy_ANGUS_0.5" -> ["buy", "ANGUS", "0.5"]
    data = callback_query.data.split('_')
    meat_name = data[1]
    weight = data[2]
    
    # Имя того, кто нажал на кнопку
    user_name = callback_query.from_user.first_name
    
    # Текст ответа
    answer_text = f"✅ {user_name}, принято! \nЗабронировано: {meat_name} — {weight} кг."
    
    # Отправляем уведомление (всплывающее сверху или сообщением)
    await callback_query.answer(f"Вы выбрали {weight} кг") 
    await callback_query.message.answer(answer_text)
async def main():
    logger.info("Запуск бота...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен")