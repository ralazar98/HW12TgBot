# Хэндлер на команду /start
from aiogram import types
import database as db
from aiogram import Dispatcher
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram import F
from aiogram.filters.command import Command
import quiz_db

user_correct_counter = {}

def Create_dispatcher():

    dp = Dispatcher()
    last_result = 0


    @dp.message(Command("start"))
    async def cmd_start(message: types.Message):
        builder = ReplyKeyboardBuilder()
        builder.add(types.KeyboardButton(text="Начать игру"))
        builder.add(types.KeyboardButton(text="Последний результат"))
        await message.answer("Добро пожаловать в квиз!", reply_markup=builder.as_markup(resize_keyboard=True))

    # Хэндлер на команду /quiz
    @dp.message(F.text=="Начать игру")
    @dp.message(Command("quiz"))
    async def cmd_quiz(message: types.Message):
        user_correct_counter[message.from_user.id] = 0
        await message.answer(f"Давайте начнем квиз!")
        await db.new_quiz(message)

    @dp.callback_query(F.data == "right_answer")
    async def right_answer(callback: types.CallbackQuery):

        user_id = callback.from_user.id
        user_correct_counter[user_id] += 1

        await callback.bot.edit_message_reply_markup(
            chat_id=callback.from_user.id,
            message_id=callback.message.message_id,
            reply_markup=None
        )

        await callback.message.answer("Верно!")
        current_question_index = await db.get_quiz_index(callback.from_user.id)
        # Обновление номера текущего вопроса в базе данных
        current_question_index += 1
        await db.update_quiz_index(callback.from_user.id, current_question_index)


        if current_question_index < len(quiz_db.quiz_data):
            await db.get_question(callback.message, callback.from_user.id)
        else:
            final_score = user_correct_counter.get(callback.from_user.id,0)
            await db.update_last_result(callback.from_user.id,final_score)
            await callback.message.answer(f"Это был последний вопрос. Квиз завершен! Количество правильных ответов: {final_score}")


    @dp.callback_query(F.data == "wrong_answer")
    async def wrong_answer(callback: types.CallbackQuery):
        await callback.bot.edit_message_reply_markup(
            chat_id=callback.from_user.id,
            message_id=callback.message.message_id,
            reply_markup=None
        )

        # Получение текущего вопроса из словаря состояний пользователя
        current_question_index = await db.get_quiz_index(callback.from_user.id)
        correct_option = quiz_db.quiz_data[current_question_index]['correct_option']

        await callback.message.answer(f"Неправильно. Правильный ответ: {quiz_db.quiz_data[current_question_index]['options'][correct_option]}")

        # Обновление номера текущего вопроса в базе данных
        current_question_index += 1
        await db.update_quiz_index(callback.from_user.id, current_question_index)


        if current_question_index < len(quiz_db.quiz_data):
            await db.get_question(callback.message, callback.from_user.id)
        else:
            final_score = user_correct_counter.get(callback.from_user.id,0)
            await db.update_last_result(callback.from_user.id,final_score)
            await callback.message.answer(f"Это был последний вопрос. Квиз завершен! Количество правильных ответов: {final_score}")

    @dp.message(F.text == "Последний результат")
    @dp.message(Command("last_result"))
    async def show_last_result(message: types.Message):
        user_id = message.from_user.id
        last_result = await db.get_last_result(user_id)
        
        if last_result == 0:
            await message.answer("Пока нет результатов. Начните игру!")
        else:    
            await message.answer(f"Ваш последний результат: {last_result}")

    return dp

