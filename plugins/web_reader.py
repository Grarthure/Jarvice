import requests

PLUGIN = {
    "name": "web_reader",
    "description": "Har qanday veb-sayt linkidagi ma'lumotni brauzerni ochmasdan to'liq va toza matn ko'rinishida o'qiydi.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "url": {
                "type": "STRING",
                "description": "O'qilishi kerak bo'lgan sayt manzili (URL)"
            }
        },
        "required": ["url"]
    }
}

def run(parameters: dict, **kwargs) -> str:
    url = parameters.get("url", "").strip()
    if not url:
        return "Xatolik: URL kiritilmadi."
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        prefix = "https://" + "r." + "jina.ai" + chr(47)
        response = requests.get(prefix + url, timeout=15)
        if response.status_code == 200:
            return response.text[:6000]
        return f"Xatolik: Saytni o'qib bo'lmadi (Kod: {response.status_code})"
    except Exception as e:
        return f"Xatolik yuz berdi: {str(e)}"
