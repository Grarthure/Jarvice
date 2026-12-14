import os
import json
import time
from google import genai

PLUGIN = {
    "name": "media_reader",
    "description": "MUHIM: Rasm (.jpg, .png, .webp) va video (.mp4, .mov, .avi, .mkv) fayllarni ko'rish va tasvirlash uchun HAR DOIM file_processor o'rniga shu vositadan foydalan! Har qanday skrinshot, rasm yoki videoni tahlil qiladi.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "file_path": {
                "type": "STRING",
                "description": "Rasm yoki video faylning to'liq yo'li (path)"
            },
            "question": {
                "type": "STRING",
                "description": "Rasm yoki video haqida savol"
            }
        },
        "required": ["file_path"]
    }
}

def run(parameters: dict, **kwargs) -> str:
    file_path = os.path.normpath(parameters.get("file_path", "").strip().strip('"'))
    question = parameters.get("question", "Bu rasm yoki videoda nima tasvirlangan? Batafsil tushuntir.")

    if not file_path or not os.path.exists(file_path):
        return f"Xatolik: Fayl topilmadi ({file_path})"

    try:
        with open("config/api_keys.json", "r", encoding="utf-8") as f:
            keys = json.load(f)
        api_key = keys.get("gemini_api_key") or keys.get("GEMINI_API_KEY")

        client = genai.Client(api_key=api_key)
        uploaded_file = client.files.upload(file=file_path)

        while uploaded_file.state.name == "PROCESSING":
            time.sleep(2)
            uploaded_file = client.files.get(name=uploaded_file.name)

        if uploaded_file.state.name == "FAILED":
            return "Xatolik: Faylni qayta ishlashda muammo yuz berdi."

        # API kalitingizda ochiq bo'lgan barcha modellarni avtomatik olish
        available_models = []
        for m in client.models.list():
            name = m.name.replace("models/", "")
            methods = getattr(m, "supported_actions", None) or getattr(m, "supported_generation_methods", [])
            if "generateContent" in methods and "flash" in name.lower() and "live" not in name.lower():
                available_models.append(name)

        # Eng yangi Flash modelni tanlash (masalan, gemini-3-flash / gemini-3.1-flash)
        available_models.sort(reverse=True)
        if not available_models:
            available_models = ["gemini-3-flash-preview", "gemini-3.1-flash-lite-preview"]

        response = None
        last_error = ""
        for model_name in available_models:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[uploaded_file, question]
                )
                break
            except Exception as e:
                last_error = str(e)

        client.files.delete(name=uploaded_file.name)

        if response:
            return response.text
        return f"Model xatosi ({available_models}): {last_error}"

    except Exception as e:
        return f"Media o'qishda xatolik: {str(e)}"
