# Telegramda 'My Notes' nomli bot yaratish bo'yicha bosqichma-bosqich…

> general · 2026-12-10 22:01 → 2026-12-10 22:02 · 6 rounds · 1.4 min

**Task:** Telegramda 'My Notes' nomli bot yaratish bo'yicha bosqichma-bosqich qo'llanma tayyorlash. BotFather bilan ishlash, bot tokenini olish va oddiy qaydlar botini dasturlash asoslarini kiritish.

---

Telegramda **'My Notes'** botini yaratish bo'yicha bosqichma-bosqich qo'llanma:

Ushbu qo'llanma sizga Telegram botini ro'yxatdan o'tkazishdan tortib, uni Python tilida dasturlashgacha bo'lgan barcha qadamlarni ko'rsatib beradi.

---

### 1-bosqich: BotFather orqali bot yaratish va Token olish

Telegramdagi barcha botlar rasmiy **@BotFather** orqali yaratiladi.

1.  Telegramda [@BotFather](https://t.me/BotFather) botini qidiring va kirib `/start` bosing.
2.  Yangi bot yaratish uchun `/newbot` buyrug'ini yuboring.
3.  **Botga nom bering:** Masalan, `My Notes Bot`.
4.  **Username tanlang:** Username oxiri `_bot` bilan tugashi shart (masalan, `my_notes_sample_bot`).
5.  Bot yaratilgach, BotFather sizga **HTTP API token** beradi (masalan, `734562819:AAHq...`). Bu tokenni saqlab qo'ying, u botni boshqarish uchun kalit hisoblanadi.

---

### 2-bosqich: Dasturlash muhitini tayyorlash

Botni ishga tushirish uchun kompyuteringizda **Python** o'rnatilgan bo'lishi kerak.

1.  Python o'rnatilganini tekshiring: `python --version`.
2.  Bot bilan ishlash uchun eng qulay kutubxonalardan biri bo'lgan `pyTelegramBotAPI` ni o'rnating. Terminal yoki buyruqlar satriga quyidagini yozing:
    ```bash
    pip install pyTelegramBotAPI
    ```

---

### 3-bosqich: Bot kodini yozish

Yangi papka oching va u yerda `my_notes_bot.py` faylini yarating. Quyidagi kodni nusxalab, faylga joylashtiring:

```python
import telebot

# BotFather'dan olingan tokenni shu yerga qo'ying
TOKEN = "SIZNING_BOT_TOKENINGIZ"
bot = telebot.TeleBot(TOKEN)

# Qaydlarni vaqtincha saqlash uchun lug'at (Dictionary)
# Eslatma: Bot o'chirilsa, bu ma'lumotlar o'chib ketadi.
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
    bot.send_message(chat_id, "Barcha qaydlar o'chirildi. 🗑")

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
```

---

### 4-bosqich: Botni ishga tushirish

1.  Faylni saqlang.
2.  Terminalda fayl joylashgan papkaga o'ting va quyidagi buyruqni bering:
    ```bash
    python my_notes_bot.py
    ```
3.  Endi Telegramga o'tib, o'z botingizga xabar yuboring!

---

### Botning imkoniyatlari:
*   **Xabar yuborish:** Har qanday matnli xabarni bot avtomatik ravishda qayd sifatida saqlaydi.
*   `/notes`: Barcha saqlangan qaydlarni raqamlangan ro'yxat ko'rinishida chiqaradi.
*   `/clear`: Ro'yxatni tozalaydi.
*   `/start`: Botni boshlash va yo'riqnoma olish.

**Keyingi qadamlar:** Kelajakda ma'lumotlar bot o'chganda ham saqlanib qolishi uchun **SQLite** yoki **PostgreSQL** kabi ma'lumotlar bazasini ulab o'rganishingiz mumkin.


---

## Working notes

- [22:01] Task received: Create a step-by-step guide on creating a 'My Notes' Telegram bot, including BotFather, getting token, and Python programming basics.
- [22:02] Libraries to use: 'python-telegram-bot' (most popular) or 'pyTelegramBotAPI' (easy for beginners). I'll use 'aiogram' or 'telebot' (pyTelegramBotAPI) for simplicity in a "My Notes" bot. Actually, 'telebot' is very beginner-friendly for a simple "echo" style notes bot.
- [22:02] Structure of the guide: 1. Introduction. 2. Step 1: Registering the bot with @BotFather. 3. Step 2: Preparing the Environment (Python, library installation). 4. Step 3: Writing the basic code (Simple note storage in memory or a file). 5. Step 4: Running the bot. 6. Conclusion and future improvements (Database).
