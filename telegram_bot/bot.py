from telegram import (
    Update,
    ReplyKeyboardMarkup,
    KeyboardButton
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
import requests
import json

from config import *


# ============================================================
#   /start — отримує session_id з QR
# ============================================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if len(context.args) == 0:
        await update.message.reply_text(
            "❌ Помилка: session_id не передано.\n"
            "Перейдіть через QR-код із сайту."
        )
        return

    session_id = context.args[0]
    context.user_data["session_id"] = session_id

    kb = ReplyKeyboardMarkup(
        [[KeyboardButton("📱 Надіслати номер", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await update.message.reply_text(
        "🔐 Надішли свій номер телефону:",
        reply_markup=kb
    )


# ============================================================
#   КРОК 1 — ОТРИМАННЯ НОМЕРУ
# ============================================================
async def get_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not update.message.contact:
        return

    phone = update.message.contact.phone_number
    session_id = context.user_data.get("session_id")

    if not session_id:
        await update.message.reply_text("❌ Помилка: session_id не знайдено.")
        return

    try:
        resp = requests.post(
            f"{API_BASE}/telegram/finish",
            json={
                "session_id": session_id,
                "telegram_id": update.effective_user.id,
                "phone": phone
            },
            timeout=5
        )

    except Exception as e:
        await update.message.reply_text("❌ Сервер недоступний.")
        print("REQUEST ERROR:", e)
        return

    # Перевіряємо що це точно JSON
    try:
        data = resp.json()
    except json.JSONDecodeError:
        print("RAW RESPONSE:", resp.text)
        await update.message.reply_text("❌ Помилка на сервері. Спробуйте ще раз.")
        return

    # Обробка статусів
    status = data.get("status")

    if status == "ask_nick_login":
        await update.message.reply_text("🔑 Введи свій ігровий нік (для входу):")

    elif status == "ask_nick_register":
        await update.message.reply_text("📝 Введи нік для реєстрації:")

    else:
        await update.message.reply_text("❌ Невідома відповідь від сервера.")


# ============================================================
#   КРОК 2 — ОТРИМАННЯ НІКУ
# ============================================================
async def get_nick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    nick = update.message.text.strip()
    session_id = context.user_data.get("session_id")

    if not session_id:
        return  # ігноруємо текстові повідомлення не у сесії

    try:
        resp = requests.post(
            f"{API_BASE}/telegram/finish",
            json={
                "session_id": session_id,
                "telegram_id": update.effective_user.id,
                "nick": nick
            },
            timeout=5
        )

    except Exception as e:
        print("FINISH ERROR:", e)
        await update.message.reply_text("❌ Сервер недоступний.")
        return

    # Ловимо JSON
    try:
        data = resp.json()
    except json.JSONDecodeError:
        print("RAW RESPONSE:", resp.text)
        await update.message.reply_text("❌ Сервер повернув неправильну відповідь.")
        return

    status = data.get("status")
    msg = data.get("msg")

    if status == "ok":
        await update.message.reply_text("✅ Успішно! Можеш повертатись на сайт.")
        del context.user_data["session_id"]

    elif msg == "wrong_nick":
        await update.message.reply_text("❌ Невірний нік! Спробуй ще раз.")

    elif msg == "nick_taken":
        await update.message.reply_text("❌ Нік зайнятий! Введи інший.")

    else:
        await update.message.reply_text("❌ Помилка. Спробуйте ще раз.")


# ============================================================
#   ЗАПУСК БОТА
# ============================================================
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.CONTACT, get_contact))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, get_nick))

    print("🚀 Бот запущений...")
    app.run_polling()


if __name__ == "__main__":
    main()
