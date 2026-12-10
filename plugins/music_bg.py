import ctypes
import os
import subprocess

_yt_proc = None
_ffplay_proc = None
_is_paused = False

kernel32 = ctypes.windll.kernel32 if os.name == "nt" else None
ntdll = ctypes.windll.ntdll if os.name == "nt" else None

PLUGIN = {
    "name": "background_music_stream",
    "description": "MUHIM: Qo'shiq yoki musiqa qo'yish, pauza qilish, davom ettirish (resume/unpause) va to'xtatish (stop/end task) buyruqlarida BRAUZERNI YOKI VIDEO OYNANI OCHMASDAN doimo shu vositani ishlat! Fayl yuklamasdan onlayn strim orqali fonda ijro etadi.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Harakat turi: 'play' (qo'shiq qo'yish), 'pause' (vaqtincha pauza), 'resume' (pauzadan davom ettirish), 'stop' (butunlay to'xtatib xotirani tozalash)"
            },
            "query": {
                "type": "STRING",
                "description": "Qo'shiq yoki ijrochi nomi (action 'play' bo'lsa)"
            },
            "volume": {
                "type": "INTEGER",
                "description": "Ovoz balandligi 10 dan 100 gacha (standart 70)"
            }
        },
        "required": ["action"]
    }
}

def _suspend_or_resume(pid: int, suspend: bool):
    if not kernel32 or not ntdll:
        return
    handle = kernel32.OpenProcess(0x0800, False, pid)
    if handle:
        if suspend:
            ntdll.NtSuspendProcess(handle)
        else:
            ntdll.NtResumeProcess(handle)
        kernel32.CloseHandle(handle)

def _kill_all():
    global _yt_proc, _ffplay_proc, _is_paused
    if _ffplay_proc and _ffplay_proc.poll() is None and _is_paused:
        _suspend_or_resume(_ffplay_proc.pid, False)

    for proc in (_ffplay_proc, _yt_proc):
        if proc and proc.poll() is None:
            if os.name == "nt":
                subprocess.run(
                    ["taskkill", "/F", "/PID", str(proc.pid), "/T"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
            else:
                proc.kill()
    _yt_proc = None
    _ffplay_proc = None
    _is_paused = False

def run(parameters: dict, player=None, session_memory=None) -> str:
    global _yt_proc, _ffplay_proc, _is_paused
    action = parameters.get("action")
    query = parameters.get("query", "").strip()
    volume = max(10, min(100, parameters.get("volume", 70)))

    if action == "stop":
        _kill_all()
        return "Musiqa to'xtatildi va xotiradan butunlay tozalandi."

    if action == "pause":
        if not _ffplay_proc or _ffplay_proc.poll() is not None:
            return "Hozir musiqa ijro etilmayapti."
        if not _is_paused:
            _suspend_or_resume(_ffplay_proc.pid, True)
            _is_paused = True
            return "Musiqa pauza qilindi."
        return "Musiqa allaqachon pauzada."

    if action == "resume":
        if not _ffplay_proc or _ffplay_proc.poll() is not None:
            return "Davom ettirish uchun faol musiqa yo'q."
        if _is_paused:
            _suspend_or_resume(_ffplay_proc.pid, False)
            _is_paused = False
            return "Musiqa davom ettirilmoqda."
        return "Musiqa allaqachon ijro etilmoqda."

    if action == "play":
        if not query:
            return "Qaysi qo'shiqni qo'yish kerakligini ayting."

        _kill_all()
        try:
            title_res = subprocess.run(
                ["yt-dlp", "--get-title", f"ytsearch1:{query}"],
                capture_output=True,
                text=True,
                timeout=12,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            )
            title = title_res.stdout.strip() or query

            _yt_proc = subprocess.Popen(
                ["yt-dlp", "-f", "bestaudio", "-o", "-", "--quiet", f"ytsearch1:{query}"],
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            )
            _ffplay_proc = subprocess.Popen(
                ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", "-volume", str(volume), "-i", "pipe:0"],
                stdin=_yt_proc.stdout,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            )
            _yt_proc.stdout.close()
            _is_paused = False

            return f"Orqa fonda qo'yildi: {title}"
        except Exception as e:
            _kill_all()
            return f"Musiqa strim xatosi: {str(e)}"

    return "Noma'lum buyruq."
