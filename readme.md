# JARVIS — Custom Background AI Assistant

A customized, voice-controlled personal AI assistant built on top of **FatihMakes Mark-LVIII** and powered by the **Gemini Live API** (`gemini-3.1-flash-live-preview`).

JARVIS is designed to run quietly in the background without stealing window focus, opening a browser, or interrupting your workflow. It combines voice interaction with background controls for Telegram, GitHub, music playback, and Obsidian-based long-term memory.

> **Project status:** Working locally. Configuration and external services are required before first use.

## ✨ Features

### 🎙️ Voice control and interruption
- Uses Gemini Live API for real-time voice interaction.
- Uses **Vosk** for offline keyword recognition.
- The interruption recognizer listens specifically for the word **“Stop”**, allowing speech playback to be interrupted without relying on the online model.

### Telegram — background control
Implemented in `plugins/telegram_bg.py` using Telethon (MTProto).

- Send direct messages.
- Read unread personal messages across multiple chats.
- Inspect chat history.
- Run without opening Telegram Desktop.

### GitHub and Git — background automation
Implemented in `plugins/github_bg.py` using GitHub CLI (`gh`) and Git.

- Create public or private repositories.
- List recent repositories.
- Check repository status.
- Run `git add`, `git commit`, and `git push` from the assistant.

### 🎵 Background music streaming
Implemented in `plugins/music_bg.py`.

- Stream audio using `yt-dlp` and `ffplay`.
- Pipe audio directly between processes instead of saving the audio file to disk.
- Pause and resume playback using process control.
- Stop playback by terminating the player process.

### 🧠 Obsidian long-term memory
Implemented in `plugins/obsidian_bg.py`.

- Reads Markdown files from a local Obsidian vault.
- Organizes notes into JARVIS's long-term memory store.
- Supports folders such as `About Me`, `Work & Career`, `Projects`, `Goals & Dreams`, and `Preferences`.
- Stores synchronized data in `memory/long_term.json`.

---

## 🛠️ Requirements

| Requirement | Details |
|---|---|
| Operating system | Windows 10 or Windows 11 |
| Python | 3.11 or 3.12 |
| Git | Required for Git operations |
| GitHub CLI | Required for GitHub automation |
| FFmpeg | Must include `ffplay` and be available in `PATH` |
| Gemini API key | Required for Gemini Live API |
| Telegram API credentials | `api_id` and `api_hash` from [my.telegram.org](https://my.telegram.org) |
| Obsidian | Optional; required only if you use Obsidian synchronization |

## 🚀 Installation

### 1. Install Python

Install **Python 3.11 or 3.12** from:

- https://www.python.org/downloads/windows/

During installation, enable **Add Python to PATH**.

Verify:

```powershell
python --version
pip --version
```

### 2. Install Git

Download Git for Windows:

- https://git-scm.com/download/win

Verify:

```powershell
git --version
```

### 3. Install FFmpeg and FFplay

JARVIS uses **FFplay** for background audio playback. FFplay is distributed with FFmpeg, so install a Windows build that includes it.

1. Download a Windows build from https://www.gyan.dev/ffmpeg/builds/.
2. Choose an **essentials** or **full** build and extract the archive.
3. Locate the folder containing `ffmpeg.exe` and `ffplay.exe` (usually the `bin` folder).
4. Add that `bin` folder to your Windows **PATH** environment variable.
5. Close and reopen your terminal.

Verify that both commands are available:

```powershell
ffmpeg -version
ffplay -version
```

If `ffplay` is not recognized, the FFmpeg `bin` folder was not added to PATH correctly. JARVIS's music feature will not work until `ffplay` is available.

### 4. Install GitHub CLI

Install GitHub CLI:

```powershell
winget install --id GitHub.cli -e
```

Close and reopen your terminal, then authenticate:

```powershell
gh auth login
```

Verify:

```powershell
gh --version
gh auth status
```

### 5. Clone the repository

Replace the repository URL below with the actual URL of your JARVIS repository.

```powershell
git clone <YOUR_REPOSITORY_URL>
cd Jarvice
```

### 6. Install Python dependencies

Run the project's setup script:

```powershell
python setup.py
```

Install the plugin dependencies:

```powershell
python -m pip install telethon "yt-dlp[default]" vosk
```

If the project has a `requirements.txt`, install its dependencies as well:

```powershell
python -m pip install -r requirements.txt
```

### 7. Configure Gemini

Create or obtain an API key in [Google AI Studio](https://aistudio.google.com/).

Add the key to the configuration location expected by the project. The example configuration path is:

```text
config/api_keys.json
```

Use the exact key name and JSON structure expected by your code. Do not commit this file or share the key publicly.

### 8. Configure Telegram

1. Open https://my.telegram.org.
2. Sign in and create an application to obtain your `api_id` and `api_hash`.
3. Add those values to the configuration used by `plugins/telegram_bg.py`.
4. From the project root, run the one-time login command below, replacing the placeholders with your own credentials:

```powershell
python -c "from telethon.sync import TelegramClient; TelegramClient('jarvis_tg_session', YOUR_API_ID, 'YOUR_API_HASH').start()"
```

Complete the Telegram login flow. This creates a local session file, typically:

```text
jarvis_tg_session.session
```

Keep this file private. Anyone with access to a valid session file may be able to access your Telegram account.

### 9. Configure Obsidian

Open:

```text
plugins/obsidian_bg.py
```

Set `VAULT_PATH` to the full path of your local Obsidian vault. For example:

```python
VAULT_PATH = r"C:\Users\YourUser\Documents\Obsidian\YourVault"
```

Use the actual path on your computer. Obsidian synchronization is optional.

### 10. Configure Vosk

Make sure the Vosk speech-recognition model required by the project is downloaded and placed in the directory expected by the Vosk configuration in your code.

If the model path is configured in `plugins/` or a settings file, update it to match the folder where you extracted the model. The Vosk model is separate from the Python package installed with `pip`.

---

## ▶️ Run JARVIS

From the project root:

```powershell
python main.py
```

## 🗣️ Example voice commands

| Feature | Example |
|---|---|
| Interrupt speech | “Stop” |
| Telegram | “Check my unread personal messages.” |
| Telegram | “Send ‘On my way’ to @username on Telegram.” |
| GitHub | “Create a private GitHub repository named my-app.” |
| Git | “Push my project folder to GitHub.” |
| Music | “Play The Weeknd — Starboy in the background.” |
| Music | “Pause the music.” / “Resume the music.” / “Stop the music.” |
| Obsidian | “Sync my Obsidian vault.” |
| Memory | “What projects am I working on?” |

The exact commands supported depend on the intents and handlers implemented in the current project version.

---

## 📁 Main project modules

```text
Jarvice/
├── main.py
├── setup.py
├── config/
│   └── api_keys.json
├── plugins/
│   ├── telegram_bg.py
│   ├── github_bg.py
│   ├── music_bg.py
│   └── obsidian_bg.py
├── memory/
│   └── long_term.json
└── README.md
```

This is a simplified overview. Your actual repository may contain additional files and directories.

## 🔐 Security

Before pushing the project to GitHub, make sure private configuration, session files, and personal memory data are excluded from version control.

Add rules like these to `.gitignore`:

```gitignore
# API keys and secrets
config/api_keys.json
.env
.env.*

# Telegram sessions
*.session
*.session-journal

# Personal memory
memory/long_term.json

# Python
__pycache__/
*.py[cod]
.venv/
venv/

# Local editor / OS files
.vscode/
.idea/
.DS_Store
Thumbs.db
```

**Important:** Never commit Gemini API keys, Telegram API credentials, Telegram session files, or personal Obsidian data. If a secret is accidentally pushed, revoke or rotate it immediately; deleting it in a later commit does not remove it from Git history.

## 🧰 Troubleshooting

**`ffplay` is not recognized**

- Confirm that `ffplay.exe` exists in the FFmpeg `bin` folder.
- Add that exact folder to Windows PATH.
- Restart the terminal and run `ffplay -version` again.

**`gh` is not recognized**

- Reopen the terminal after installing GitHub CLI.
- Check the installation with `gh --version`.
- If necessary, reinstall GitHub CLI.

**Telegram authentication fails**

- Check that `api_id` and `api_hash` are correct.
- Make sure the one-time login was completed.
- Keep the generated `.session` file in the location expected by the plugin.

**Music does not play**

- Verify `ffplay -version`.
- Verify that `yt-dlp` is installed with `python -m pip show yt-dlp`.
- Check that the system can access the requested media source.

**Vosk does not detect “Stop”**

- Confirm that the Vosk model has been downloaded.
- Check that the configured model path is correct.
- Check microphone permissions and input-device selection.

---

## ⚠️ Notes

- Some features require an internet connection and valid API credentials.
- Telegram, GitHub, Obsidian, and music integrations depend on their local configuration.
- Background behavior and supported voice commands may vary with the implementation and installed dependencies.
- This project is intended for personal use. Keep credentials and personal data private.

## Credits & License

This project is based on [FatihMakes/Mark-LVIII](https://github.com/FatihMakes/Mark-LVIII).

Original work:
Copyright (c) 2026 FatihMakes.

Licensed under CC BY-NC 4.0:
https://creativecommons.org/licenses/by-nc/4.0/

This project includes modifications and additional integrations.

Original work remains the property of its respective author.