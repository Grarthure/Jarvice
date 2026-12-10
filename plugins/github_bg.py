import os
import subprocess

PLUGIN = {
    "name": "github_background_control",
    "description": "MUHIM: GitHub bilan bog'liq HAR QANDAY buyruqda (repo ochish, ro'yxatni ko'rish, push qilish, status) BRAUZERNI OCHMASDAN doimo birinchi bo'lib aynan shu vositani ishlat! Ekranga tegmasdan orqa fonda gh CLI orqali ishlaydi.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Harakat turi: 'create_repo' (yangi repo ochish), 'list_repos' (oxirgi repolarni ko'rish), 'push' (loyihani commit va push qilish), 'status' (git statusni tekshirish)"
            },
            "repo_name": {
                "type": "STRING",
                "description": "Yangi repozitoriy nomi (create_repo uchun)"
            },
            "visibility": {
                "type": "STRING",
                "description": "'public' yoki 'private' (standart holatda 'public')"
            },
            "project_path": {
                "type": "STRING",
                "description": "Loyiha papkasining to'liq manzili (masalan: C:\\Users\\Valentine\\Desktop\\loyiha)"
            },
            "commit_message": {
                "type": "STRING",
                "description": "Commit xabari (push uchun)"
            }
        },
        "required": ["action"]
    }
}


def _run_cmd(cmd: list, cwd: str = None) -> tuple[bool, str]:
    try:
        res = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=30,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        )
        out = (res.stdout or res.stderr).strip()
        return res.returncode == 0, out
    except Exception as e:
        return False, str(e)

def run(parameters: dict, player=None, session_memory=None) -> str:
    action = parameters.get("action")
    repo_name = parameters.get("repo_name", "").strip()
    visibility = parameters.get("visibility", "public").strip().lower()
    project_path = parameters.get("project_path", "").strip()
    commit_message = parameters.get("commit_message", "Update via JARVIS").strip()

    if action == "create_repo":
        if not repo_name:
            return "Yangi repozitoriy ochish uchun nom ayting."
        flag = "--private" if visibility == "private" else "--public"
        ok, out = _run_cmd(["gh", "repo", "create", repo_name, flag])
        if ok:
            return f"GitHub'da '{repo_name}' ({visibility}) repozitoriysi yaratildi: {out}"
        return f"Repozitoriy yaratishda xato: {out}"

    elif action == "list_repos":
        ok, out = _run_cmd(["gh", "repo", "list", "--limit", "5"])
        if ok:
            return f"Oxirgi repozitoriylaringiz:\n{out}"
        return f"Ro'yxatni olishda xato: {out}"

    elif action == "status":
        if not project_path or not os.path.isdir(project_path):
            return "Tekshirish uchun to'g'ri loyiha papkasi manzilini ko'rsating."
        ok, out = _run_cmd(["git", "status", "-s"], cwd=project_path)
        if ok:
            return f"O'zgargan fayllar:\n{out}" if out else "Loyihada yangi o'zgarishlar yo'q."
        return f"Git status xatosi: {out}"

    elif action == "push":
        if not project_path or not os.path.isdir(project_path):
            return "Push qilish uchun to'g'ri loyiha papkasi manzilini ko'rsating."
        _run_cmd(["git", "add", "."], cwd=project_path)
        _run_cmd(["git", "commit", "-m", commit_message], cwd=project_path)
        ok, out = _run_cmd(["git", "push"], cwd=project_path)
        if ok:
            return f"Loyiha GitHub'ga muvaffaqiyatli push qilindi ('{commit_message}')."
        return f"Push qilishda xato: {out}"

    return "Noma'lum GitHub buyrug'i."
