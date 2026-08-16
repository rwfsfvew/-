import logging
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, CommandObject
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler


API_TOKEN = '8692247315:AAG0bCxeUI6tIhGZrSc3FM1eCYAyl5CoHI8'
DAILY_NORM = 2000  

logging.basicConfig(level=logging.INFO)


bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
scheduler = AsyncIOScheduler()


users_db = {}


async def send_water_reminder(user_id: int):
    try:
        await bot.send_message(
            chat_id=user_id, 
            text="Не забывай пить воду! Выпей стакан воды. 💧"
        )
    except Exception as e:
        logging.error(f"Не удалось отправить напоминание пользователю {user_id}: {e}")


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    if user_id not in users_db:
        users_db[user_id] = {"drank": 0, "reminder_hours": None}
    
    welcome_text = (
        "Привет! Я бот «Умное напоминание о воде». 🤖💧\n\n"
        "Я помогу тебе следить за водным балансом. Вот мои команды:\n"
        "🍏 /start — приветствие и инструкция.\n"
        "⏱️ /setreminder [часы] — настроить интервал напоминаний (например, `/setreminder 2`).\n"
        "🥛 /drank [объем] — записать выпитую воду в мл (например, `/drank 300`).\n"
        "📊 /status — узнать, сколько воды выпито и сколько осталось до нормы."
    )
    await message.answer(welcome_text)


@dp.message(Command("setreminder"))
async def cmd_setreminder(message: types.Message, command: CommandObject):
    user_id = message.from_user.id
    
    if user_id not in users_db:
        users_db[user_id] = {"drank": 0, "reminder_hours": None}

    if not command.args:
        await message.answer("Пожалуйста, укажите интервал в часах. Пример: /setreminder 1 или `/setreminder 2`")
        return

    try:
        hours = int(command.args)
        if hours <= 0:
            raise ValueError
    except ValueError:
        await message.answer("Интервал должен быть целым числом больше нуля (например, 1 или 2).")
        return

    users_db[user_id]["reminder_hours"] = hours
    job_id = f"reminder_{user_id}"

    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)

    scheduler.add_job(
        send_water_reminder,
        trigger="interval",
        hours=hours,
        id=job_id,
        args=[user_id]
    )

    await message.answer(f"Напоминания успешно настроены! Бот будет напоминать пить воду каждые {hours} час(а)/ов.")


@dp.message(Command("drank"))
async def cmd_drank(message: types.Message, command: CommandObject):
    user_id = message.from_user.id
    
    if user_id not in users_db:
        users_db[user_id] = {"drank": 0, "reminder_hours": None}

    if not command.args:
        await message.answer("Укажите количество выпитой воды в миллилитрах. Пример: `/drank 300`")
        return

    try:
        ml = int(command.args)
        if ml <= 0:
            raise ValueError
    except ValueError:
        await message.answer("Количество воды должно быть целым положительным числом.")
        return

    users_db[user_id]["drank"] += ml
    total_drank = users_db[user_id]["drank"]

    await message.answer(f"Записано: +{ml} мл воды. Всего за сегодня выпито: {total_drank} мл.")


@dp.message(Command("status"))
async def cmd_status(message: types.Message):
    user_id = message.from_user.id
    
    if user_id not in users_db:
        users_db[user_id] = {"drank": 0, "reminder_hours": None}

    drank = users_db[user_id]["drank"]
    left = DAILY_NORM - drank

    if left <= 0:
        status_text = f"📊 Вы выпили {drank} мл. Поздравляем! Вы выполнили дневную норму в {DAILY_NORM} мл! 🎉"
    else:
        status_text = (
            f"📊 **Ваш водный баланс:**\n"
            f"Выпито: {drank} мл\n"
            f"Осталось до дневной нормы ({DAILY_NORM} мл): {left} мл."
        )

    await message.answer(status_text, parse_mode="Markdown")



async def main():
    scheduler.start()
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())