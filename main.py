import asyncio
import logging
from aiogram import Bot
import const
import database as db
import handlers

logging.basicConfig(level=logging.INFO)

# Объект бота
bot = Bot(token=const.API_TOKEN)


# Запуск процесса поллинга новых апдейтов
async def main():
    await db.create_table()
    dp = handlers.Create_dispatcher()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())