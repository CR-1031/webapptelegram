from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import WebAppInfo
import asyncio
import json
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация бота
bot = Bot('7588068465:AAFKxOCWUcJ6vIG5lplLioWzVwwHkNJqwYU')

# УКАЖИТЕ ВАШ РЕАЛЬНЫЙ ID ГРУППЫ
admin_chat = '-1002844378337'  # Замените на ваш реальный ID!

dp = Dispatcher()


@dp.message(Command("start"))
async def start_command(message: types.Message):
    web_app_button = types.KeyboardButton(
        text="📝 Заполнить форму",
        web_app=WebAppInfo(
            url="https://ваш-сайт.com/index.html"  # Замените на ваш URL
        )
    )

    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[[web_app_button]],
        resize_keyboard=True,
        one_time_keyboard=False
    )

    await message.answer(
        "👋 Привет!\n\n"
        "Я бот для сбора данных. Нажмите кнопку ниже, чтобы заполнить форму регистрации.\n\n"
        "После заполнения данные автоматически придут в этот чат.",
        reply_markup=keyboard
    )


@dp.message(Command("chatid"))
async def chatid(message: types.Message):
    await message.answer(f"Чат ID: `{message.chat.id}`", parse_mode="Markdown")
    logger.info(f"Запрошен Chat ID: {message.chat.id}")


@dp.message()
async def handle_web_app_data(message: types.Message):
    if message.web_app_data:
        try:
            user_data = json.loads(message.web_app_data.data)

            response_text = (
                "📋 *Новые данные от пользователя:*\n\n"
                f"👤 *Псевдоним:* {user_data.get('username', 'Не указано')}\n"
                f"📧 *Email:* `{user_data.get('email', 'Не указано')}`\n"
                f"🕒 *Время:* {user_data.get('timestamp', 'Неизвестно')}\n"
                f"🆔 *ID пользователя:* `{user_data.get('user_id', 'Неизвестно')}`\n"
                f"👨 *Имя:* {user_data.get('first_name', 'Неизвестно')}\n\n"
                "✅ *Данные успешно получены!*"
            )

            # Отправляем пользователю
            await message.answer(
                response_text,
                parse_mode="Markdown"
            )

            # ВАЖНО: Отправляем в админский чат!
            if admin_chat:
                try:
                    await bot.send_message(
                        chat_id=admin_chat,
                        text=response_text,
                        parse_mode="Markdown"
                    )
                    logger.info(f"✅ Данные отправлены в админский чат: {admin_chat}")
                except Exception as e:
                    logger.error(f"❌ Ошибка отправки в админский чат: {e}")

            logger.info(f"Получены данные: {user_data}")

        except json.JSONDecodeError:
            await message.answer("❌ Ошибка при обработке данных.")
            logger.error("Ошибка JSON")
        except Exception as e:
            await message.answer("❌ Произошла непредвиденная ошибка.")
            logger.error(f"Ошибка: {e}")
    else:
        await message.answer(
            "Нажмите кнопку '📝 Заполнить форму' для регистрации.\n"
            "Или используйте команду /start для получения кнопки."
        )


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("Бот запущен!")
    if admin_chat:
        logger.info(f"Админский чат: {admin_chat}")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен")