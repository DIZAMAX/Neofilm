import telebot
import sqlite3
import time

TOKEN = "8552147169:AAHfHGznAKnb_ZL8NoUzJbBGqJhPblO8Wbc"
CHANNEL_ID = -1003637841533   # o'zingning private kanal ID
ADMIN_ID = 8160352949          # o'z Telegram ID ing

bot = telebot.TeleBot(TOKEN)

db = sqlite3.connect("bot.db", check_same_thread=False)
cursor = db.cursor()

# TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS movies (
    code TEXT,
    post_id INTEGER
)
""")
db.commit()


# ---------------- START ----------------
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "🎬 Kino kodini yuboring"
    )


# ---------------- ADD ----------------
@bot.message_handler(commands=['add'])
def add_movie(message):
    if message.from_user.id != ADMIN_ID:
        return

    try:
        _, code, post_id = message.text.split()
        cursor.execute(
            "INSERT INTO movies VALUES (?, ?)",
            (code.upper(), int(post_id))
        )
        db.commit()
        bot.send_message(message.chat.id, "✅ Kino qo‘shildi")
    except:
        bot.send_message(
            message.chat.id,
            "❌ Format: /add A101 5"
        )


# ---------------- DELETE ONE ----------------
@bot.message_handler(commands=['del'])
def delete_movie(message):
    if message.from_user.id != ADMIN_ID:
        return

    try:
        _, code, post_id = message.text.split()
        cursor.execute(
            "DELETE FROM movies WHERE code=? AND post_id=?",
            (code.upper(), int(post_id))
        )
        db.commit()

        if cursor.rowcount > 0:
            bot.send_message(message.chat.id, "🗑 O‘chirildi")
        else:
            bot.send_message(message.chat.id, "❌ Topilmadi")
    except:
        bot.send_message(
            message.chat.id,
            "❌ Format: /del A101 5"
        )


# ---------------- DELETE FULL CODE ----------------
@bot.message_handler(commands=['delcode'])
def delete_code(message):
    if message.from_user.id != ADMIN_ID:
        return

    try:
        _, code = message.text.split()
        cursor.execute(
            "DELETE FROM movies WHERE code=?",
            (code.upper(),)
        )
        db.commit()

        if cursor.rowcount > 0:
            bot.send_message(message.chat.id, "🗑 Kod to‘liq o‘chirildi")
        else:
            bot.send_message(message.chat.id, "❌ Kod topilmadi")
    except:
        bot.send_message(
            message.chat.id,
            "❌ Format: /delcode A101"
        )


# ---------------- LIST ----------------
@bot.message_handler(commands=['list'])
def list_code(message):
    if message.from_user.id != ADMIN_ID:
        return

    try:
        _, code = message.text.split()
        cursor.execute(
            "SELECT post_id FROM movies WHERE code=?",
            (code.upper(),)
        )
        results = cursor.fetchall()

        if results:
            text = f"📂 {code} ichida:\n"
            for row in results:
                text += f"• Post ID: {row[0]}\n"
            bot.send_message(message.chat.id, text)
        else:
            bot.send_message(message.chat.id, "❌ Kod topilmadi")
    except:
        bot.send_message(
            message.chat.id,
            "❌ Format: /list A101"
        )


# ---------------- SEND MOVIE WITH PROGRESS ----------------
@bot.message_handler(func=lambda m: True)
def send_movie(message):
    code = message.text.upper()

    cursor.execute(
        "SELECT post_id FROM movies WHERE code=?",
        (code,)
    )
    results = cursor.fetchall()

    if not results:
        bot.send_message(message.chat.id, "❌ Kod topilmadi")
        return

    total = len(results)

    progress_msg = bot.send_message(
        message.chat.id,
        f"⏳ Yuborilmoqda... (0/{total})"
    )

    count = 0

    for row in results:
        count += 1

        bot.forward_message(
            message.chat.id,
            CHANNEL_ID,
            row[0]
        )

        bot.edit_message_text(
            f"⏳ Yuborilmoqda... ({count}/{total})",
            message.chat.id,
            progress_msg.message_id
        )

        time.sleep(0.5)

    bot.edit_message_text(
        f"✅ Yuborish tugadi! ({total}/{total})",
        message.chat.id,
        progress_msg.message_id
    )


# ---------------- RUN ----------------
bot.polling(none_stop=True)
