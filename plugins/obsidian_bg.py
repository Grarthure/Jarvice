import os
import sys
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from memory.memory_manager import update_memory

VAULT_PATH = Path(r"D:\Full-Stack\Datas\Eshkhuvvatofff")

# Obsidian papkalari -> JARVIS long_term.json kategoriyalari xaritasi
FOLDER_TO_CATEGORY = {
    "01 - about me": "identity",
    "02 - work & career": "identity",
    "03 - projects": "projects",
    "04 - gaming": "preferences",
    "05 - music": "preferences",
    "06 - anime, movies & series": "preferences",
    "07 - hobbies": "preferences",
    "08 - personality & psychology": "identity",
    "09 - aesthetics & lifestyle": "preferences",
    "10 - goals & dreams": "wishes",
    "11 - values & beliefs": "identity",
    "12 - preferences": "preferences",
}

def sync_obsidian_to_jarvis_memory() -> int:
    """Obsidian Vault ichidagi barcha .md fayllarni o'qib, JARVIS long_term.json xotirasiga yuklaydi."""
    if not VAULT_PATH.is_dir():
        return 0

    updates = {
        "identity": {},
        "preferences": {},
        "projects": {},
        "relationships": {},
        "wishes": {},
        "notes": {},
    }
    count = 0

    for md_file in VAULT_PATH.rglob("*.md"):
        if any(part.startswith(".") for part in md_file.parts):
            continue
        try:
            text = md_file.read_text(encoding="utf-8").strip()
            if not text:
                continue

            rel_parts = md_file.relative_to(VAULT_PATH).parts
            top_folder = rel_parts[0].lower() if len(rel_parts) > 1 else ""
            category = FOLDER_TO_CATEGORY.get(top_folder, "notes")

            # Fayl nomidan toza kalit (key) yasaydi
            key = md_file.stem.lower().replace(" ", "_").replace("-", "_")
            clean_text = " ".join(line.strip("#*-> ") for line in text.splitlines() if line.strip())

            updates[category][key] = clean_text
            count += 1
        except Exception:
            continue

    if count > 0:
        update_memory(updates)
    return count

# JARVIS ishga tushganda avtomatik sinxronlash
_synced_count = sync_obsidian_to_jarvis_memory()

PLUGIN = {
    "name": "obsidian_vault_sync",
    "description": "Obsidian Vault (D:\\Full-Stack\\Datas\\Eshkhuvvatofff) ma'lumotlarini JARVIS xotirasi (long_term.json) bilan sinxronlaydi, qidiradi yoki yangi ma'lumot qo'shadi.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Harakat: 'sync' (Obsidian'dan xotirani qayta yangilash), 'search' (Obsidian fayllaridan qidirish), 'write' (Obsidian'ga yangi qayd yozish)"
            },
            "query": {
                "type": "STRING",
                "description": "Qidiruv so'zi yoki yangi qayd nomi"
            },
            "content": {
                "type": "STRING",
                "description": "Yoziladigan matn (action 'write' bo'lsa)"
            }
        },
        "required": ["action"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    action = parameters.get("action")
    query = parameters.get("query", "").strip()
    content = parameters.get("content", "").strip()

    if action == "sync":
        n = sync_obsidian_to_jarvis_memory()
        return f"Obsidian'dagi {n} ta fayl JARVIS xotirasiga (long_term.json) muvaffaqiyatli sinxronlandi."

    elif action == "search":
        if not query:
            return "Nimani qidirish kerakligini ayting."
        matches = []
        for md_file in VAULT_PATH.rglob("*.md"):
            if any(part.startswith(".") for part in md_file.parts):
                continue
            try:
                text = md_file.read_text(encoding="utf-8")
                if query.lower() in text.lower() or query.lower() in md_file.stem.lower():
                    snippet = text[:250].replace("\n", " ").strip()
                    matches.append(f"[{md_file.stem}]: {snippet}")
            except Exception:
                continue
        return "\n".join(matches[:5]) if matches else f"'{query}' bo'yicha ma'lumot topilmadi."

    elif action == "write":
        if not content:
            return "Yozish uchun matn ayting."
        title = query if query else f"Jarvis Note {datetime.now().strftime('%Y-%m-%d')}"
        safe_title = "".join(c for c in title if c not in r'\/:*?"<>|').strip()
        target = VAULT_PATH / f"{safe_title}.md"
        target.write_text(
            (target.read_text(encoding="utf-8") if target.exists() else "") + f"\n- [{datetime.now().strftime('%H:%M')}] {content}\n",
            encoding="utf-8"
        )
        sync_obsidian_to_jarvis_memory()
        return f"Obsidian'ga yozildi va xotira yangilandi: {safe_title}.md"

    return "Noma'lum buyruq."
