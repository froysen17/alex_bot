import asyncio
import logging
import glob
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder

# --- НАСТРОЙКИ ---
BOT_TOKEN = "8637154818:AAEM9xcknbXhZROBgUc05FUoy-w7rOZ1Ryc"  # Твой токен
ADMIN_CHAT_ID = 1222259915  # Твой ID
# -----------------

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


# --- Класс для машины состояний (все 5 вопросов) ---
class Form(StatesGroup):
    age = State()          # Вопрос 1
    interest = State()      # Вопрос 2
    capital = State()       # Вопрос 3
    username = State()      # Вопрос 4 (ручной ввод)
    call_ready = State()    # Вопрос 5


# --- Клавиатуры для вопросов ---

# Вопрос 1: Возраст (в столбик)
def get_age_keyboard():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="15-16 лет", callback_data="age_15_16"))
    builder.add(InlineKeyboardButton(text="16-17 лет", callback_data="age_16_17"))
    builder.add(InlineKeyboardButton(text="18-19 лет", callback_data="age_18_19"))
    builder.add(InlineKeyboardButton(text="20+ лет", callback_data="age_20_plus"))
    builder.adjust(1)
    return builder.as_markup()

# Вопрос 2: Заработок (в столбик)
def get_interest_keyboard():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="Работаю в найме", callback_data="interest_work"))
    builder.add(InlineKeyboardButton(text="Учусь в школе / Унике", callback_data="interest_study"))
    builder.add(InlineKeyboardButton(text="Работаю на себя / фриланс", callback_data="interest_self"))
    builder.add(InlineKeyboardButton(text="Не работаю", callback_data="interest_not_work"))
    builder.adjust(1)
    return builder.as_markup()

# Вопрос 3: Капитал (в столбик)
def get_capital_keyboard():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="0", callback_data="capital_0"))
    builder.add(InlineKeyboardButton(text="5000 - 10.000", callback_data="capital_5_10"))
    builder.add(InlineKeyboardButton(text="10.000 - 20.000", callback_data="capital_10_20"))
    builder.add(InlineKeyboardButton(text="20.000 - 30.000", callback_data="capital_20_30"))
    builder.add(InlineKeyboardButton(text="30.000 - 50.000", callback_data="capital_30_50"))
    builder.adjust(1)
    return builder.as_markup()

# Вопрос 5: Созвон (в столбик)
def get_call_keyboard():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="Да, газ", callback_data="call_yes"))
    builder.add(InlineKeyboardButton(text="Нет", callback_data="call_no"))
    builder.adjust(1)
    return builder.as_markup()


# --- Обработчики ---

# Команда /start с фото (БЕЗ КНОПКИ)
@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    user_name = message.from_user.first_name
    
    # Текст сообщения
    caption = (
        f"{user_name}, привет!⚡️\n\n"
        f"На связи Алекс!\n\n"
        f"🎁Чтобы залететь в закрытый канал нужно пройти небольшую анкету - "
        f"буквально 2 минуты твоего времени\n\n"
        f"Полетели к вопросам👇"
    )
    
    # Ищем любое фото в папке
    photo_found = None
    for ext in ['*.jpg', '*.jpeg', '*.png', '*.gif']:
        photos = glob.glob(ext)
        if photos:
            photo_found = photos[0]
            print(f"📸 Использую фото: {photo_found}")
            break
    
    # Отправляем с фото если нашли
    if photo_found:
        try:
            photo = FSInputFile(photo_found)
            await message.answer_photo(
                photo=photo,
                caption=caption
            )
        except:
            await message.answer(text=caption)
    else:
        await message.answer(text=caption)
    
    # Сразу задаем первый вопрос (без кнопки)
    await message.answer(
        "1/5 Сколько тебе сейчас лет? 👇",
        reply_markup=get_age_keyboard()
    )
    await state.set_state(Form.age)


# Ответ на вопрос 1 (возраст)
@dp.callback_query(Form.age)
async def process_age(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    age_mapping = {
        "age_15_16": "15-16 лет",
        "age_16_17": "16-17 лет",
        "age_18_19": "18-19 лет",
        "age_20_plus": "20+ лет"
    }
    user_age = age_mapping.get(callback.data, "Не указано")
    await state.update_data(age=user_age)
    
    # Вопрос 2
    await callback.message.answer(
        "2/5 Чем ты сейчас интересуешься/занимаешься из направлений заработка?🔥",
        reply_markup=get_interest_keyboard()
    )
    await state.set_state(Form.interest)


# Ответ на вопрос 2 (интересы)
@dp.callback_query(Form.interest)
async def process_interest(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    interest_mapping = {
        "interest_work": "Работаю в найме",
        "interest_study": "Учусь в школе / Унике",
        "interest_self": "Работаю на себя / фриланс",
        "interest_not_work": "Не работаю"
    }
    user_interest = interest_mapping.get(callback.data, "Не указано")
    await state.update_data(interest=user_interest)
    
    # Вопрос 3
    await callback.message.answer(
        "3/5 Какой свободный капитал у тебя есть на данный момент?",
        reply_markup=get_capital_keyboard()
    )
    await state.set_state(Form.capital)


# Ответ на вопрос 3 (капитал)
@dp.callback_query(Form.capital)
async def process_capital(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    capital_mapping = {
        "capital_0": "0",
        "capital_5_10": "5000 - 10.000",
        "capital_10_20": "10.000 - 20.000",
        "capital_20_30": "20.000 - 30.000",
        "capital_30_50": "30.000 - 50.000"
    }
    user_capital = capital_mapping.get(callback.data, "Не указано")
    await state.update_data(capital=user_capital)
    
    # Вопрос 4 (ручной ввод)
    await callback.message.answer(
        "4/5 Напиши свой юз в тг⚡️\n\n"
        "В формате: @akbartovarka"
    )
    await state.set_state(Form.username)


# Ответ на вопрос 4 (username - текстовое сообщение)
@dp.message(Form.username)
async def process_username(message: types.Message, state: FSMContext):
    user_username = message.text.strip()
    await state.update_data(username=user_username)
    
    # Вопрос 5
    await message.answer(
        "5/5 Готов выйти на небольшой созвон со мной в формате интервью для улучшения качества контента?⚡️",
        reply_markup=get_call_keyboard()
    )
    await state.set_state(Form.call_ready)


# Ответ на вопрос 5 (созвон)
@dp.callback_query(Form.call_ready)
async def process_call_ready(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    call_mapping = {
        "call_yes": "Да, газ",
        "call_no": "Нет"
    }
    user_call = call_mapping.get(callback.data, "Не указано")
    await state.update_data(call_ready=user_call)
    
    # Получаем все сохраненные данные
    user_data = await state.get_data()
    
    # Отправка данных админу (тебе)
    user = callback.from_user
    admin_message = (
        f"📋 <b>Новая анкета заполнена!</b>\n\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"👤 Имя: {user.first_name}\n"
        f"📛 Фамилия: {user.last_name if user.last_name else 'Не указана'}\n"
        f"🧑‍💻 Юзернейм: @{user.username if user.username else 'Нет'}\n"
        f"🔗 Ссылка: <a href='tg://user?id={user.id}'>тык</a>\n\n"
        f"📊 <b>Ответы:</b>\n"
        f"1. Возраст: {user_data.get('age', 'Не указано')}\n"
        f"2. Занятость: {user_data.get('interest', 'Не указано')}\n"
        f"3. Капитал: {user_data.get('capital', 'Не указано')}\n"
        f"4. Telegram юзер: {user_data.get('username', 'Не указано')}\n"
        f"5. Созвон: {user_data.get('call_ready', 'Не указано')}"
    )
    
    try:
        await bot.send_message(ADMIN_CHAT_ID, admin_message, parse_mode="HTML")
        # Пользователю ничего не отправляем
    except Exception as e:
        logging.error(f"Ошибка отправки админу: {e}")
    
    await state.clear()


# --- Запуск ---
async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    print("🚀 Бот Алекс запущен!")
    print(f"👑 Админ ID: {ADMIN_CHAT_ID}")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())