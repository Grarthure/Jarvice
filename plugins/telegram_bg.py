import asyncio
import threading
from telethon import TelegramClient

API_ID = 37182129
API_HASH = "0ee10b96774f2350ae43c625f17add20"

loop = asyncio.new_event_loop()
client = None

def _start_loop():
    global client
    asyncio.set_event_loop(loop)
    client = TelegramClient("jarvis_tg_session", API_ID, API_HASH, loop=loop)
    loop.run_until_complete(client.connect())
    loop.run_forever()

threading.Thread(target=_start_loop, daemon=True).start()

PLUGIN = {
    "name": "telegram_background_control",
    "description": "Telegram orqali ekranni ochmasdan orqa fonda kontaktlarga SMS xabar yuboradi yoki oxirgi xabarlarni o'qiydi.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Harakat turi: 'send' (xabar yuborish), 'read' (oxirgi xabarlarni o'qish), 'unread' (o'qilmagan xabarlarni tekshirish)"
            },
            "recipient": {
                "type": "STRING",
                "description": "Qabul qiluvchining @username nomi, telefon raqami (+998...), Telegramdagi ismi yoki 'Saved Messages'"
            },
            "message": {
                "type": "STRING",
                "description": "Yuboriladigan xabar matni"
            }
        },
        "required": ["action"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    action = parameters.get("action")
    recipient = parameters.get("recipient", "").strip()
    message = parameters.get("message", "").strip()

    async def _task():
        if not client or not await client.is_user_authorized():
            return "Telegram sessiyasi ulanmagan."

        target = recipient
        if recipient.lower() in ["saved messages", "me", "o'zimga", "saqlangan xabarlar"]:
            target = "me"
        elif recipient and not recipient.startswith("@") and not recipient.startswith("+"):
            async for dialog in client.iter_dialogs(limit=50):
                if recipient.lower() in dialog.name.lower():
                    target = dialog.entity
                    break

        if action == "send":
            if not target or not message:
                return "Xabar yuborish uchun qabul qiluvchi va xabar matni kerak."
            await client.send_message(target, message)
            return f"Telegram'da {recipient} ga xabar yuborildi."

        elif action == "read":
            if not target:
                return "Qaysi chatni o'qish kerakligini ayting."
            msgs = await client.get_messages(target, limit=3)
            if not msgs:
                return f"{recipient} bilan xabarlar topilmadi."
            result = []
            for m in reversed(msgs):
                if m.text:
                    sender = "Siz" if m.out else recipient
                    result.append(f"{sender}: {m.text}")
            return " | ".join(result) if result else "Matnli xabarlar topilmadi."

        elif action == "unread":
            unread_chats = []
            async for dialog in client.iter_dialogs(limit=30):
                if dialog.unread_count > 0:
                    unread_chats.append(f"{dialog.name} ({dialog.unread_count} ta)")
            return "O'qilmagan chatlar: " + ", ".join(unread_chats) if unread_chats else "Yangi o'qilmagan xabarlar yo'q."

        return "Noma'lum Telegram buyrug'i."

    try:
        future = asyncio.run_coroutine_threadsafe(_task(), loop)
        return future.result(timeout=15)
    except Exception as e:
        return f"Telegram xatosi: {repr(e)}"
