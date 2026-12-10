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
    "description": "MUHIM: Telegram'da shaxsiy xabarlarni (DM/lichka) tekshirish, kelgan BARCHA yangi o'qilmagan xabarlarni to'liq o'qish va xabar yuborish uchun EKRANNI SCREENSHOT QILMASDAN doimo shu vositani ishlat! Kanallarni emas, faqat shaxsiy xabarlarni o'qiydi.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Harakat turi: 'unread' (barcha shaxsiy chatlardagi barcha yangi o'qilmagan xabarlarni to'liq o'qish), 'read' (ma'lum bir odam bilan xabarlarni o'qish), 'send' (xabar yuborish)"
            },
            "recipient": {
                "type": "STRING",
                "description": "Qabul qiluvchining @username nomi, telefon raqami, ismi yoki 'Saved Messages'"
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

        target = None
        if recipient:
            if recipient.lower() in ["saved messages", "me", "o'zimga", "saqlangan xabarlar"]:
                target = "me"
            elif recipient.startswith("@") or recipient.startswith("+"):
                target = recipient
            else:
                async for dialog in client.iter_dialogs(limit=60):
                    if recipient.lower() in dialog.name.lower():
                        target = dialog.entity
                        break
                if not target:
                    target = recipient

        if action == "send":
            if not target or not message:
                return "Xabar yuborish uchun qabul qiluvchi va xabar matni kerak."
            await client.send_message(target, message)
            return f"Telegram'da {recipient} ga xabar yuborildi."

        elif action == "unread":
            all_unread_blocks = []
            async for dialog in client.iter_dialogs(limit=50):
                # Faqat shaxsiy foydalanuvchilar (botlar va kanallar bundan mustasno)
                if dialog.is_user and not dialog.entity.bot and dialog.unread_count > 0:
                    count = min(dialog.unread_count, 20)
                    msgs = await client.get_messages(dialog.entity, limit=count)
                    texts = []
                    for m in reversed(msgs):
                        if m.text:
                            texts.append(m.text)
                        else:
                            texts.append("[Media/Ovozli xabar]")
                    joined = " ; ".join(texts)
                    all_unread_blocks.append(f"{dialog.name} ({dialog.unread_count} ta yangi xabar): {joined}")

            if not all_unread_blocks:
                return "Shaxsiy chatlarda (lichkada) yangi o'qilmagan xabarlar yo'q."
            return "Kelgan barcha yangi shaxsiy xabarlar:\n" + "\n".join(all_unread_blocks)

        elif action == "read":
            # Agar aniq odam aytilmagan bo'lsa, o'qilmagan barcha shaxsiy xabarlarni o'qiydi
            if not target:
                all_unread_blocks = []
                async for dialog in client.iter_dialogs(limit=50):
                    if dialog.is_user and not dialog.entity.bot and dialog.unread_count > 0:
                        count = min(dialog.unread_count, 20)
                        msgs = await client.get_messages(dialog.entity, limit=count)
                        texts = [m.text if m.text else "[Media]" for m in reversed(msgs)]
                        all_unread_blocks.append(f"{dialog.name} ({dialog.unread_count} ta): " + " ; ".join(texts))
                if all_unread_blocks:
                    return "Kelgan barcha yangi shaxsiy xabarlar:\n" + "\n".join(all_unread_blocks)
                return "Yangi o'qilmagan shaxsiy xabarlar yo'q. Aniq bir odam ismini aytsangiz, oxirgi xabarlarini o'qib beraman."

            msgs = await client.get_messages(target, limit=5)
            if not msgs:
                return f"{recipient} bilan xabarlar topilmadi."
            result = []
            for m in reversed(msgs):
                if m.text:
                    sender = "Siz" if m.out else recipient
                    result.append(f"{sender}: {m.text}")
            return f"{recipient} bilan oxirgi xabarlar:\n" + " | ".join(result) if result else "Matnli xabarlar topilmadi."

        return "Noma'lum Telegram buyrug'i."

    try:
        future = asyncio.run_coroutine_threadsafe(_task(), loop)
        return future.result(timeout=15)
    except Exception as e:
        return f"Telegram xatosi: {repr(e)}"
