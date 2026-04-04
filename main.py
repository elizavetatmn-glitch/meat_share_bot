import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# Свой парсер импортируем из соседнего файла
from parser_logic import parse_meat_list

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

# --- Настройка MongoDB ---
# Используем адрес, который работает с твоим Docker-контейнером
client = AsyncIOMotorClient("mongodb://localhost:27018")
db = client.meat_share_db
collection = db.orders

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- КОМАНДА /START ---
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Привет! Пришли мне список мяса с ценами RM, и я помогу собрать заказ.")

# --- КОМАНДА /LIST (Просмотр заказов из базы) ---
@dp.message(Command("list"))
async def show_orders(message: types.Message):
    try:
        # 1. Считаем итоги по каждому виду мяса
        pipeline = [
            {"$group": {"_id": "$meat_name", "total_weight": {"$sum": "$weight"}}}
        ]
        totals_cursor = collection.aggregate(pipeline)
        totals = await totals_cursor.to_list(length=100)

        if not totals:
            await message.answer("📦 Список заказов пока пуст.")
            return

        text = "📊 **ИТОГО К ЗАКУПКЕ:**\n"
        for t in totals:
            text += f"• {t['_id']}: **{t['total_weight']:.1f} кг**\n"
        
        text += "\n👤 **ДЕТАЛИЗАЦИЯ:**\n"
        
        # 2. Получаем все подробности
        cursor = collection.find({}).sort("meat_name", 1)
        all_orders = await cursor.to_list(length=100)
        
        current_meat = ""
        for o in all_orders:
            meat = o.get('meat_name', 'Мясо')
            if meat != current_meat:
                text += f"\n--- {meat} ---\n"
                current_meat = meat
            
            name = o.get('user_name', 'Кто-то')
            weight = o.get('weight', 0)
            text += f"  └ {name}: {weight} кг\n"

        await message.answer(text, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Ошибка при подсчете веса: {e}")
        await message.answer("Не удалось посчитать вес. Проверь данные в базе!")
# --- ОБРАБОТКА ТЕКСТА ИЗ WHATSAPP ---
@dp.message()
async def handle_meat_text(message: types.Message):
    if "RM" in message.text:
        items = parse_meat_list(message.text)
        if not items:
            await message.answer("Не удалось распознать список. Проверь формат!")
            return

        for item in items:
            builder = InlineKeyboardBuilder()
            # Формируем данные для кнопок
            builder.button(text="0.5 кг", callback_data=f"buy_{item['name']}_0.5")
            builder.button(text="1.0 кг", callback_data=f"buy_{item['name']}_1.0")
            builder.button(text="Весь кусок", callback_data=f"buy_{item['name']}_all")
            builder.adjust(3) 

            caption = (
                f"🥩 **{item['name']}**\n"
                f"💰 Цена: {item['price']} RM/кг\n"
                f"⚖️ Ср. вес: {item['avg_weight']} кг"
            )
            await message.answer(caption, reply_markup=builder.as_markup(), parse_mode="Markdown")
    else:
        await message.answer("Пришли список мяса (должно быть слово RM).")

# --- ОБРАБОТКА НАЖАТИЯ КНОПОК (Запись в БД) ---
@dp.callback_query(lambda c: c.data.startswith('buy_'))
async def process_callback_buy(callback_query: types.CallbackQuery):
    data = callback_query.data.split('_')
    meat_name = data[1]
    weight_str = data[2]
    user_name = callback_query.from_user.first_name
    user_id = callback_query.from_user.id

    # Сохраняем в MongoDB
  # Превращаем строку "0.5" в число 0.5 для расчетов
    # Если нажали "Весь кусок", временно запишем 0 или средний вес
    # 1. Готовим данные
    filter_query = {
        "user_id": user_id, 
        "meat_name": meat_name
    }
    
    update_data = {
        "$set": {
            "user_name": user_name,
            "weight": weight_val,
            "date": callback_query.message.date
        }
    }

    try:
        # 2. update_one с upsert=True: 
        # Если записи нет — создаст, если есть — обновит только вес
        await collection.update_one(filter_query, update_data, upsert=True)
        
        await callback_query.answer(f"Обновлено: {weight_str} кг")
        await callback_query.message.answer(
            f"✅ {user_name}, твоя бронь на **{meat_name}** обновлена до **{weight_str} кг**!"
        )
    except Exception as e:
        logger.error(f"Ошибка обновления в БД: {e}")
        await callback_query.answer("Ошибка сохранения!")

    order_doc = {
        "user_id": user_id,
        "user_name": user_name,
        "meat_name": meat_name,
        "weight": weight_val,  # Теперь это число!
        "date": callback_query.message.date 
    }

    try:
        await collection.insert_one(order_doc)
        # Отвечаем пользователю
        await callback_query.answer(f"Записано: {weight_str} кг")
        await callback_query.message.answer(f"✅ {user_name}, бронь на **{meat_name}** ({weight_str}) сохранена в базу!")
    except Exception as e:
        logger.error(f"Ошибка записи в БД: {e}")
        await callback_query.answer("Ошибка сохранения!")

# --- ЗАПУСК ---
async def main():
    logger.info("Бот запущен и готов к работе!")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен")