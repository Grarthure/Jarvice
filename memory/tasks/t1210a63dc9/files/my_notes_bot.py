import telebot

# BotFather'dan olingan tokenni shu yerga qo'ying
TOKEN = "YOUR_BOT_TOKEN_HERE"
bot = telebot.TeleBot(TOKEN)

# Oddiy xotira (vaqtinchalik saqlash uchun)
# Haqiqiy loyihada ma'lumotlar bazasidan foydalanish tavsiya etiladi
user_notes = {}

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Salom! Men 'My Notes' botiman. \n"
                          "Menga biror matn yuboring va men uni saqlab qo'yaman.\n"
                          "Qaydlarni ko'rish uchun /notes buyrug'ini bering.")

@bot.message_handler(commands=['notes'])
def show_notes(message):
    chat_id = message.chat.id
    if chat_id in user_notes and user_notes[chat_id]:
        notes_text = "\n".join([f"{i+1}. {note}" for i, note in enumerate(user_notes[chat_id])])
        bot.send_message(chat_id, f"Sizning qaydlaringiz:\n\n{notes_text}")
    else:
        bot.send_message(chat_id, "Hozircha hech qanday qayd yo'q.")

@bot.message_handler(commands=['clear'])
def clear_notes(message):
    chat_id = message.chat.id
    user_notes[chat_id] = []
    bot.send_message(chat_id, "Barcha qaydlar o'chirildi.")

@bot.message_handler(func=lambda message: True)
def save_note(message):
    chat_id = message.chat.id
    note = message.text
    
    if chat_id not in user_notes:
        user_notes[chat_id] = []
    
    user_notes[chat_id].append(note)
    bot.reply_to(message, "Qayd saqlandi! ✅")

print("Bot ishga tushdi...")
bot.infinity_polling()
