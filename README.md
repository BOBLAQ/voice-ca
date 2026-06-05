# 🎙️ Jarvis — Local AI Voice Assistant for Windows

A lightweight, always-listening voice assistant for Windows that controls your PC — no cloud, no subscriptions, no GPU required.

Say **"Jarvis"** and give a command. That's it.

---

## ✨ Features

- 🎤 **Wake word detection** — always listening for "Jarvis" in the background
- 🖥️ **System tray** — runs silently, no terminal window
- 📂 **Open folders** — Downloads, Documents, Desktop, and more
- 🚀 **Launch apps** — Chrome, Brave, VS Code, Epic Games, and more
- 🌐 **Open websites** — YouTube, YouTube Music, GitHub, Gmail, and more
- 🔍 **Search files** — finds files across your common folders by name
- 🔊 **Volume control** — volume up, down, mute
- ⚡ **Fast** — no heavy AI model, just Whisper tiny for speech recognition

---

## 🖥️ Requirements

- Windows 10 / 11
- Python 3.11 ([download](https://www.python.org/downloads/release/python-3119/))
- A free [Picovoice AccessKey](https://console.picovoice.ai/) (wake word engine)
- Microphone

---

## 🚀 Setup

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/jarvis-voice.git
cd jarvis-voice
```

### 2. Get your free Picovoice key
- Go to [console.picovoice.ai](https://console.picovoice.ai/)
- Sign up free (no credit card)
- Copy your AccessKey from the dashboard

### 3. Add your key to jarvis.py
Open `jarvis.py` and replace line 20:
```python
PICOVOICE_KEY = "paste-your-key-here"
```

### 4. Install dependencies
Double-click **`install.bat`** — it creates a virtual environment and installs everything.

### 5. Run
Double-click **`run.bat`** — a **J icon** appears in your system tray.

### 6. Auto-start with Windows (optional)
Double-click **`add_to_startup.bat`** to launch Jarvis automatically on login.
Run `remove_from_startup.bat` to undo.

---

## 🗣️ Example Commands

| You say | What happens |
|---|---|
| *"Jarvis, open Chrome"* | Launches Chrome |
| *"Jarvis, open Downloads"* | Opens Downloads folder |
| *"Jarvis, open YouTube Music"* | Opens music.youtube.com |
| *"Jarvis, open my budget report"* | Finds and opens that file |
| *"Jarvis, search for project files"* | Opens Windows Search |
| *"Jarvis, volume up"* | Increases system volume |
| *"Jarvis, open VS Code"* | Launches VS Code |
| *"Jarvis, open Epic Games"* | Launches Epic launcher |
| *"Jarvis, exit"* | Closes Jarvis |

---

## 📦 Tech Stack

| Tool | Role |
|---|---|
| [Picovoice Porcupine](https://picovoice.ai/) | Wake word detection ("Jarvis") |
| [faster-whisper](https://github.com/guillaumekln/faster-whisper) | Voice → text (runs offline) |
| [pyttsx3](https://github.com/nateshmbhat/pyttsx3) | Text → speech (offline) |
| [sounddevice](https://python-sounddevice.readthedocs.io/) | Microphone audio capture |
| [pystray](https://github.com/moses-palmer/pystray) | System tray icon |

---

## ➕ Adding More Apps or Websites

Open `jarvis.py` and find the `APPS`, `WEBSITES`, or `FOLDERS` dictionaries. Adding a new entry looks like:

```python
("spotify",): r"C:\Users\YourName\AppData\Roaming\Spotify\Spotify.exe",
```

---

## ⚠️ Note on API Key

Your Picovoice AccessKey is personal — **do not commit it to GitHub**.  
Either paste it directly in `jarvis.py` locally (and add `jarvis.py` to `.gitignore`),  
or load it from a `.env` file which is already gitignored.

---

## 📄 License

MIT — free to use, modify, and share.
