import telebot
import os
from telebot import types

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))
bot = telebot.TeleBot(TOKEN)

# Временное хранилище жалоб
storage = {}  # user_id : [list_of_messages]


# ------------------ /start ------------------
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    storage[user_id] = []

    photo_url = "https://i.imgur.com/BDXJz8D.jpeg"  # замени на свою картинку

    # Кнопки
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("✔️ Готово")

    # Картинка + текст №1
    bot.send_photo(
        user_id,
        photo_url,
        caption=(
            "Привет, этот бот не нарушает закон или конфиденциальность пользователя.\n"
            "Бот создан для развлечения и не имеет ничего против кого-то/чего-то."
        )
    )

    # Текст №2
    bot.send_message(
        user_id,
        "👋 Привет! Отправь жалобу о скамере с доказательствами, и мы его добавим в список.\n"
        "Будь тем, кто помогает комьюнити оберегаться от мошенников.\n"
        "Спасибо за твою помощь ❤️",
        reply_markup=markup
    )


# ------------- Приём всех сообщений (доказательств) -------------
@bot.message_handler(content_types=['text', 'photo', 'video', 'document'])
def collect_data(message):
    user_id = message.chat.id

    # Если отправил "Готово" — отправляем заявку
    if message.text == "✔️ Готово" or message.text == "/send":
        return send_application(message)

    # Сохраняем доказательство
    if user_id not in storage:
        storage[user_id] = []

    storage[user_id].append(message)

    bot.send_message(user_id, "📥 Получено! Можешь отправлять ещё, либо нажать ✔️ Готово")


# ------------------ Отправка заявки админу ------------------
def send_application(message):
    user_id = message.chat.id

    if user_id not in storage or len(storage[user_id]) == 0:
        bot.send_message(user_id, "❗ У вас нет данных для отправки.")
        return

    bot.send_message(user_id, "⏳ Отправляем вашу заявку...")

    bot.send_message(ADMIN_ID, f"📨 Новая заявка от @{message.from_user.username} (ID {user_id})")

    for msg in storage[user_id]:

        if msg.content_type == "text":
            bot.send_message(ADMIN_ID, msg.text)

        elif msg.content_type == "photo":
            bot.send_photo(ADMIN_ID, msg.photo[-1].file_id)

        elif msg.content_type == "video":
            bot.send_video(ADMIN_ID, msg.video.file_id)

        elif msg.content_type == "document":
            bot.send_document(ADMIN_ID, msg.document.file_id)

    # Ответ пользователю
    bot.send_message(
        user_id,
        "✅ Ваша заявка отправлена и обрабатывается!\nСпасибо за вашу помощь ❤️"
    )

    # Очищаем хранилище
    storage[user_id] = []


print("Бот запущен!")
bot.infinity_polling()
