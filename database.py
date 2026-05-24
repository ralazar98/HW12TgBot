import aiosqlite
import const
import quiz_db
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram import types

async def get_quiz_index(user_id):
     # Подключаемся к базе данных
     async with aiosqlite.connect(const.DB_NAME) as db:
        # Получаем запись для заданного пользователя
        async with db.execute('SELECT question_index FROM quiz_state WHERE user_id = (?)', (user_id, )) as cursor:
            # Возвращаем результат
            results = await cursor.fetchone()
            if results is not None:
                return results[0]
            else:
                return 0


async def update_quiz_index(user_id, index):
    # Создаем соединение с базой данных (если она не существует, она будет создана)
    async with aiosqlite.connect(const.DB_NAME) as db:
        # Вставляем новую запись или заменяем ее, если с данным user_id уже существует
        await db.execute('INSERT OR REPLACE INTO quiz_state (user_id, question_index) VALUES (?, ?)', (user_id, index))
        # Сохраняем изменения
        await db.commit()

async def create_table():
    # Создаем соединение с базой данных (если она не существует, она будет создана)
    async with aiosqlite.connect(const.DB_NAME) as db:
        # Создаем таблицу
        await db.execute('''CREATE TABLE IF NOT EXISTS quiz_state (user_id INTEGER PRIMARY KEY, question_index INTEGER, last_result INTEGER DEFAULT 0)''')
        # Сохраняем изменения
        await db.commit()

async def get_question(message, user_id):

    # Получение текущего вопроса из словаря состояний пользователя
    current_question_index = await get_quiz_index(user_id)
    correct_index = quiz_db.quiz_data[current_question_index]['correct_option']
    opts = quiz_db.quiz_data[current_question_index]['options']
    kb = generate_options_keyboard(opts, opts[correct_index])
    await message.answer(f"{quiz_db.quiz_data[current_question_index]['question']}", reply_markup=kb)


async def new_quiz(message):
    user_id = message.from_user.id
    current_question_index = 0
    await update_quiz_index(user_id, current_question_index)
    await get_question(message, user_id)

def generate_options_keyboard(answer_options, right_answer):
    builder = InlineKeyboardBuilder()

    for option in answer_options:
        builder.add(types.InlineKeyboardButton(
            text=option,
            callback_data="right_answer" if option == right_answer else "wrong_answer")
        )

    builder.adjust(1)
    return builder.as_markup()


async def update_last_result(user_id, score):
    async with aiosqlite.connect(const.DB_NAME) as db:
        await db.execute('''UPDATE quiz_state SET last_result = ? WHERE user_id = ?''', (score, user_id))
        await db.commit()

async def get_last_result(user_id):
     async with aiosqlite.connect(const.DB_NAME) as db:
        async with db.execute('''SELECT last_result FROM quiz_state WHERE user_id = (?)''', (user_id, )) as results:
            user_result = await results.fetchone()
            if  user_result is not None and  user_result[0] is not None:
                return  user_result[0]
            else:
                return 0