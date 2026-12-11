import os
import asyncio
import threading
import mimetypes
from telethon import TelegramClient
from telethon.errors import RPCError
from telethon.tl.functions.stories import SendStoryRequest
from telethon.tl.types import (
    InputPeerSelf,
    InputMediaUploadedPhoto,
    InputMediaUploadedDocument,
    DocumentAttributeVideo,
    InputPrivacyValueAllowAll,
    InputPrivacyValueAllowContacts,
    InputPrivacyValueDisallowAll,
)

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
    "description": "MUHIM: Telegram'da shaxsiy xabarlarni (DM/lichka) tekshirish, kelgan BARCHA yangi o'qilmagan xabarlarni to'liq o'qish, xabar yuborish va STORY (istoriya) joylash uchun EKRANNI SCREENSHOT QILMASDAN doimo shu vositani ishlat! Kanallarni emas, faqat shaxsiy xabarlarni o'qiydi.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Harakat turi: 'unread' (barcha shaxsiy chatlardagi barcha yangi o'qilmagan xabarlarni to'liq o'qish), 'read' (ma'lum bir odam bilan xabarlarni o'qish), 'send' (xabar yuborish), 'story' (Telegram profilga rasm yoki video story joylash)"
            },
            "recipient": {
                "type": "STRING",
                "description": "Qabul qiluvchining @username nomi, telefon raqami, ismi yoki 'Saved Messages'"
            },
            "message": {
                "type": "STRING",
                "description": "Yuboriladigan xabar matni yoki story uchun izoh (caption)"
            },
            "media_path": {
                "type": "STRING",
                "description": "Story uchun kompyuterdagi rasm yoki video faylning to'liq yo'li (masalan: C:/Users/Valentine/Pictures/rasm.jpg)"
            },
            "privacy": {
                "type": "STRING",
                "description": "Story ko'rinish sozlamasi: 'all' (hammaga - standart), 'contacts' (faqat kontaktlarga), 'private' (faqat o'zimga)"
            }
        },
        "required": ["action"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    action = parameters.get("action")
    recipient = parameters.get("recipient", "").strip()
    message = parameters.get("message", "").strip()
    media_path = parameters.get("media_path", "").strip().strip('"').strip("'")
    privacy = parameters.get("privacy", "all").strip().lower()

    async def _task():
        if not client or not await client.is_user_authorized():
            return "Telegram sessiyasi ulanmagan."

        if action == "story":
            if not media_path:
                return "Story joylash uchun rasm yoki video fayl manzilini (media_path) ko'rsating."
            
            expanded_path = os.path.expanduser(media_path)
            if not os.path.isfile(expanded_path):
                return f"Fayl topilmadi: {expanded_path}"

            mime_type, _ = mimetypes.guess_type(expanded_path)
            is_video = mime_type and mime_type.startswith("video")

            uploaded_file = await client.upload_file(expanded_path)

            if is_video:
                media = InputMediaUploadedDocument(
                    file=uploaded_file,
                    mime_type=mime_type or "video/mp4",
                    attributes=[
                        DocumentAttributeVideo(
                            duration=0,
                            w=720,
                            h=1280,
                            supports_streaming=True
                        )
                    ]
                )
            else:
                media = InputMediaUploadedPhoto(file=uploaded_file)

            if privacy == "contacts":
                privacy_rules = [InputPrivacyValueAllowContacts()]
            elif privacy == "private":
                privacy_rules = [InputPrivacyValueDisallowAll()]
            else:
                privacy_rules = [InputPrivacyValueAllowAll()]

            try:
                await client(SendStoryRequest(
                    peer=InputPeerSelf(),
                    media=media,
                    caption=message,
                    privacy_rules=privacy_rules
                ))
                return "Telegram'ga story muvaffaqiyatli joylandi!"
            except RPCError as e:
                if "PREMIUM_ACCOUNT_REQUIRED" in str(e):
                    return "Story joylash uchun Telegram Premium obunasi talab qilinadi."
                return f"Story joylashda Telegram xatosi: {e.message}"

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
        # Video yuklash uzoqroq vaqt olishi mumkinligi uchun timeout 60 soniyaga oshirildi
        return future.result(timeout=60)
    except Exception as e:
        return f"Telegram xatosi: {repr(e)}"
