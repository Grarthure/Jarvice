import os
import json
import asyncio
import threading
import mimetypes
from datetime import datetime, timedelta, timezone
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
    InputPrivacyValueAllowUsers,
)


def _load_tg_credentials():
    config_path = os.path.join("config", "api_keys.json")
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                api_id = data.get("telegram_api_id") or data.get("TELEGRAM_API_ID")
                api_hash = data.get("telegram_api_hash") or data.get("TELEGRAM_API_HASH")
                if api_id and api_hash:
                    return int(api_id), str(api_hash)
        except Exception:
            pass
    return 37182129, "0ee10b96774f2350ae43c625f17add20"


API_ID, API_HASH = _load_tg_credentials()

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
    "description": "MUHIM: Telegram'da shaxsiy xabarlarni (DM/lichka) tekshirish, kelgan BARCHA yangi o'qilmagan xabarlarni to'liq o'qish, xabar yuborish, STORY joylash va eski xabarlarni KALIT SO'Z yoki TAXMINIY SANA bo'yicha qidirish uchun EKRANNI SCREENSHOT QILMASDAN doimo shu vositani ishlat! Kanallarni emas, faqat shaxsiy xabarlarni o'qiydi.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Harakat turi: 'unread' (barcha yangi o'qilmagan xabarlarni o'qish), 'read' (ma'lum bir odam bilan oxirgi xabarlarni o'qish), 'send' (xabar yuborish), 'story' (Telegram profilga rasm yoki video story joylash), 'search' (kalit so'z va/yoki taxminiy sana bo'yicha xabarlarni qidirish)"
            },
            "recipient": {
                "type": "STRING",
                "description": "Qabul qiluvchi yoki qidirilayotgan chat egasining @username nomi, telefon raqami, ismi yoki 'Saved Messages'. Global qidiruv uchun bo'sh qoldiring."
            },
            "message": {
                "type": "STRING",
                "description": "Yuboriladigan xabar matni yoki story uchun izoh (caption)"
            },
            "query": {
                "type": "STRING",
                "description": "Qidirilayotgan kalit so'z yoki jumla ('search' harakati uchun)"
            },
            "approx_date": {
                "type": "STRING",
                "description": "Taxminiy sana 'YYYY-MM-DD' formatida (masalan: '2026-12-08'). Foydalanuvchi 'kecha', 'o'tgan hafta', '5-dekabr atrofida' desa, model buni aniq 'YYYY-MM-DD' ga aylantirib yozishi kerak."
            },
            "days_range": {
                "type": "INTEGER",
                "description": "Taxminiy sanadan necha kun oldin va keyingi oraliqni tekshirish (standart: 3 kun, ya'ni ±3 kun)"
            },
            "media_path": {
                "type": "STRING",
                "description": "Story uchun kompyuterdagi rasm yoki video faylning to'liq yo'li"
            },
            "privacy": {
                "type": "STRING",
                "description": "Story ko'rinish sozlamasi: 'all' (hammaga), 'contacts' (kontaktlarga), 'private' (faqat o'zimga)"
            }
        },
        "required": ["action"]
    }
}


def _parse_date(date_str: str):
    if not date_str:
        return None
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            dt = datetime.strptime(date_str.strip(), fmt)
            return dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def run(parameters: dict, player=None, session_memory=None) -> str:
    action = parameters.get("action")
    recipient = parameters.get("recipient", "").strip()
    message = parameters.get("message", "").strip()
    query = parameters.get("query", "").strip()
    approx_date_str = parameters.get("approx_date", "").strip()
    days_range = int(parameters.get("days_range", 3))
    media_path = parameters.get("media_path", "").strip().strip('"').strip("'")
    privacy = parameters.get("privacy", "all").strip().lower()

    async def _task():
        if not client or not await client.is_user_authorized():
            return "Telegram sessiyasi ulanmagan."

        # 1. STORY JOYLASH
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
                privacy_rules = [InputPrivacyValueAllowUsers(users=[])]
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

        # Qabul qiluvchi / Chatni aniqlash
        target = None
        if recipient:
            if recipient.lower() in ["saved messages", "me", "o'zimga", "saqlangan xabarlar"]:
                target = "me"
            elif recipient.startswith("@") or recipient.startswith("+"):
                target = recipient
            else:
                async for dialog in client.iter_dialogs(limit=80):
                    if recipient.lower() in dialog.name.lower():
                        target = dialog.entity
                        break
                if not target:
                    target = recipient

        # 2. XABARLARNI QIDIRISH (KALIT SO'Z + TAXMINIY SANA)
        if action == "search":
            if not query and not approx_date_str:
                return "Qidirish uchun kamida bitta kalit so'z (query) yoki taxminiy sana (approx_date) ayting."

            center_date = _parse_date(approx_date_str)
            if approx_date_str and not center_date:
                return f"Sana formati noto'g'ri ({approx_date_str}). YYYY-MM-DD formatida kiriting."

            start_date = (center_date - timedelta(days=days_range)).replace(hour=0, minute=0, second=0) if center_date else None
            end_date = (center_date + timedelta(days=days_range)).replace(hour=23, minute=59, second=59) if center_date else None

            offset_dt = end_date + timedelta(seconds=1) if end_date else None

            found_messages = []

            async def _collect_from_entity(entity, chat_title):
                async for m in client.iter_messages(
                    entity,
                    search=query if query else None,
                    offset_date=offset_dt,
                    limit=60
                ):
                    if start_date and m.date < start_date:
                        break
                    if end_date and m.date > end_date:
                        continue
                    if not m.text:
                        continue

                    local_dt = m.date.astimezone()
                    date_label = local_dt.strftime("%Y-%m-%d %H:%M")
                    sender_label = "Siz" if m.out else chat_title
                    found_messages.append(f"[{date_label}] {sender_label}: {m.text}")

                    if len(found_messages) >= 35:
                        break

            if target:
                chat_name = "Saved Messages" if target == "me" else recipient
                await _collect_from_entity(target, chat_name)
            else:
                async for dialog in client.iter_dialogs(limit=40):
                    if dialog.is_user and not dialog.entity.bot:
                        await _collect_from_entity(dialog.entity, dialog.name)
                        if len(found_messages) >= 35:
                            break

            if not found_messages:
                date_info = f" ({approx_date_str} ±{days_range} kun oralig'ida)" if approx_date_str else ""
                query_info = f" '{query}' so'zi bo'yicha" if query else ""
                return f"Telegram'da{date_info}{query_info} hech qanday mos xabar topilmadi."

            header = "Topilgan xabarlar"
            if approx_date_str:
                header += f" ({approx_date_str} ±{days_range} kun oralig'ida)"
            return header + ":\n" + "\n".join(found_messages)

        # 3. XABAR YUBORISH
        if action == "send":
            if not target or not message:
                return "Xabar yuborish uchun qabul qiluvchi va xabar matni kerak."
            await client.send_message(target, message)
            return f"Telegram'da {recipient} ga xabar yuborildi."

        # 4. O'QILMAGAN XABARLAR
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

        # 5. OXIRGI XABARLARNI O'QISH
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
        return future.result(timeout=60)
    except Exception as e:
        return f"Telegram xatosi: {repr(e)}"
