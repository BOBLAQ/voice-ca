#!/usr/bin/env python3
"""
Jarvis Voice Assistant
- Always listening for wake word "Hey Jarvis"
- Runs silently in system tray
- No API key needed — 100% offline
"""

import os, re, sys, wave, tempfile, subprocess, webbrowser, threading
import numpy as np
import sounddevice as sd
import pyttsx3
import pystray
from PIL import Image, ImageDraw
from faster_whisper import WhisperModel
from openwakeword.model import Model as WakeModel

USERNAME          = os.getenv("USERNAME", "User")
SAMPLERATE        = 16000
CHUNK             = 1280          # openwakeword frame size
WAKE_THRESHOLD    = 0.5           # 0.0 – 1.0, higher = less sensitive
SILENCE_THRESHOLD = 0.012
SILENCE_DURATION  = 1.5
MAX_RECORD_SECS   = 10

# ─── TTS ─────────────────────────────────────────────────────────────────────
tts      = pyttsx3.init()
tts_lock = threading.Lock()
tts.setProperty("rate", 170)
tts.setProperty("volume", 1.0)

def speak(text: str):
    print(f"  Jarvis ▶ {text}")
    with tts_lock:
        tts.say(text)
        tts.runAndWait()

# ─── WHISPER ─────────────────────────────────────────────────────────────────
print("Loading Whisper (tiny)…")
whisper = WhisperModel("tiny", device="cpu", compute_type="int8")
print("Whisper ready.")

# ─── WAKE WORD MODEL ─────────────────────────────────────────────────────────
print("Loading wake word model (hey_jarvis)…")
wake_model = WakeModel(
    wakeword_models=["hey_jarvis"],
    inference_framework="onnx"
)
print("Wake word ready.\n")

# ─── APP / FOLDER / WEBSITE DEFINITIONS ─────────────────────────────────────
def _first_existing(*paths):
    for p in paths:
        p = p.replace("{USER}", USERNAME)
        if os.path.exists(p):
            return p
    return None

APPS = {
    ("chrome", "google chrome"): _first_existing(
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ),
    ("brave", "brave browser"): _first_existing(
        r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
        r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
    ),
    ("vscode", "vs code", "visual studio code", "code"): _first_existing(
        rf"C:\Users\{USERNAME}\AppData\Local\Programs\Microsoft VS Code\Code.exe",
        r"C:\Program Files\Microsoft VS Code\Code.exe",
    ),
    ("epic", "epic games", "epic games launcher"): _first_existing(
        r"C:\Program Files (x86)\Epic Games\Launcher\Portal\Binaries\Win32\EpicGamesLauncher.exe",
        r"C:\Program Files\Epic Games\Launcher\Portal\Binaries\Win32\EpicGamesLauncher.exe",
    ),
    ("notepad",):               "notepad.exe",
    ("calculator", "calc"):     "calc.exe",
    ("task manager",):          "taskmgr.exe",
    ("settings",):              "ms-settings:",
    ("paint",):                 "mspaint.exe",
    ("file explorer", "explorer", "files"): "explorer.exe",
}

WEBSITES = {
    ("youtube music", "yt music"):  "https://music.youtube.com",
    ("youtube", "yt"):              "https://www.youtube.com",
    ("google",):                    "https://www.google.com",
    ("github",):                    "https://github.com",
    ("gmail",):                     "https://mail.google.com",
    ("twitter", "x"):               "https://twitter.com",
    ("facebook",):                  "https://www.facebook.com",
    ("whatsapp",):                  "https://web.whatsapp.com",
    ("netflix",):                   "https://www.netflix.com",
    ("chatgpt",):                   "https://chat.openai.com",
}

FOLDERS = {
    ("downloads", "download"):          os.path.expanduser("~/Downloads"),
    ("documents", "docs"):              os.path.expanduser("~/Documents"),
    ("desktop",):                       os.path.expanduser("~/Desktop"),
    ("pictures", "photos", "images"):   os.path.expanduser("~/Pictures"),
    ("music",):                         os.path.expanduser("~/Music"),
    ("videos",):                        os.path.expanduser("~/Videos"),
    ("this pc", "my computer", "computer"): "explorer.exe",
}

# ─── HELPERS ─────────────────────────────────────────────────────────────────
def _match_keys(text: str, mapping: dict):
    for keys, value in mapping.items():
        for k in keys:
            if k in text:
                return k, value
    return None, None

def find_file(name: str):
    roots = [
        os.path.expanduser("~/Desktop"),
        os.path.expanduser("~/Downloads"),
        os.path.expanduser("~/Documents"),
        os.path.expanduser("~/Pictures"),
        os.path.expanduser("~/Videos"),
        os.path.expanduser("~/Music"),
    ]
    for root in roots:
        for dirpath, _, files in os.walk(root):
            for f in files:
                if name.lower() in f.lower():
                    return os.path.join(dirpath, f)
    return None

def launch(path_or_cmd: str, label: str):
    try:
        if path_or_cmd.startswith("ms-"):
            subprocess.Popen(["start", path_or_cmd], shell=True)
        elif os.path.isabs(path_or_cmd) and os.path.exists(path_or_cmd):
            subprocess.Popen([path_or_cmd])
        else:
            subprocess.Popen(path_or_cmd, shell=True)
        speak(f"Opening {label}")
    except Exception:
        speak(f"Sorry, I couldn't open {label}")

# ─── COMMAND PROCESSOR ───────────────────────────────────────────────────────
def process(text: str):
    t = text.lower().strip()
    t = re.sub(r"[^\w\s]", "", t)
    print(f"  You ▶ {text}")

    # Exit
    if any(w in t for w in ("exit", "quit", "goodbye", "stop jarvis", "shut down")):
        speak("Goodbye!")
        os.kill(os.getpid(), 9)

    # Websites (before open/launch so "open youtube" still works)
    label, url = _match_keys(t, WEBSITES)
    if url:
        webbrowser.open(url)
        speak(f"Opening {label}")
        return

    # Open / launch / start / run
    if any(w in t for w in ("open", "launch", "start", "run")):

        label, folder_path = _match_keys(t, FOLDERS)
        if folder_path:
            if folder_path == "explorer.exe":
                subprocess.Popen("explorer.exe")
            else:
                os.startfile(folder_path)
            speak(f"Opening {label}")
            return

        label, app_path = _match_keys(t, APPS)
        if app_path:
            launch(app_path, label)
            return

        # File search fallback
        m = re.search(r"(?:open|launch|start|run)\s+(.+)", t)
        if m:
            target = m.group(1).strip()
            path = find_file(target)
            if path:
                os.startfile(path)
                speak(f"Opening {os.path.basename(path)}")
            else:
                speak(f"I couldn't find a file named {target}")
        return

    # Search
    if any(w in t for w in ("search", "find", "look for")):
        m = re.search(r"(?:search|find|look for)\s+(?:for\s+)?(.+)", t)
        if m:
            query = m.group(1).strip()
            subprocess.Popen(
                f'explorer "search-ms:query={query}&crumb=location:C:\\Users\\{USERNAME}"',
                shell=True
            )
            speak(f"Searching for {query}")
        return

    # Volume
    for phrase, key in [("volume up","[char]175"),("volume down","[char]174"),("mute","[char]173")]:
        if phrase in t:
            subprocess.Popen(
                f'powershell -c "$o=(New-Object -com wscript.shell);$o.SendKeys({key})"',
                shell=True
            )
            speak(phrase.capitalize())
            return

    speak("I didn't understand that. Try saying open, launch, search, or a website name.")

# ─── AUDIO CAPTURE ───────────────────────────────────────────────────────────
def record() -> np.ndarray:
    chunk            = int(SAMPLERATE * 0.1)
    required_silence = int(SILENCE_DURATION / 0.1)
    max_chunks       = int(MAX_RECORD_SECS / 0.1)
    parts, silent    = [], 0

    print("  🎤 Listening for command…")
    with sd.InputStream(samplerate=SAMPLERATE, channels=1, dtype="float32") as stream:
        for _ in range(max_chunks):
            data, _ = stream.read(chunk)
            parts.append(data)
            rms = float(np.sqrt(np.mean(data ** 2)))
            if rms < SILENCE_THRESHOLD:
                silent += 1
                if silent >= required_silence and len(parts) > required_silence + 2:
                    break
            else:
                silent = 0

    return np.concatenate(parts)

def transcribe(audio: np.ndarray) -> str:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp = f.name
    with wave.open(tmp, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLERATE)
        wf.writeframes((audio * 32767).astype(np.int16).tobytes())
    segs, _ = whisper.transcribe(tmp, language="en")
    text = " ".join(s.text for s in segs).strip()
    os.unlink(tmp)
    return text

# ─── WAKE WORD LOOP ──────────────────────────────────────────────────────────
def wake_word_loop(icon_holder: list):
    print("🟢 Listening for 'Hey Jarvis'…")
    with sd.InputStream(samplerate=SAMPLERATE, channels=1,
                        dtype="int16", blocksize=CHUNK) as stream:
        while True:
            data, _ = stream.read(CHUNK)
            audio_f  = data.flatten().astype(np.float32) / 32768.0
            scores   = wake_model.predict(audio_f)
            score    = scores.get("hey_jarvis", 0.0)

            if score >= WAKE_THRESHOLD:
                print(f"\n✅ Wake word detected! (score={score:.2f})")
                _set_icon(icon_holder, active=True)
                speak("Yes?")
                audio = record()
                text  = transcribe(audio)
                if text:
                    process(text)
                else:
                    speak("I didn't catch that.")
                wake_model.reset()           # clear internal state
                _set_icon(icon_holder, active=False)
                print("🟢 Listening for 'Hey Jarvis'…")

# ─── TRAY ICON ───────────────────────────────────────────────────────────────
def _make_image(active=False):
    size  = 64
    img   = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw  = ImageDraw.Draw(img)
    color = (0, 200, 100) if active else (0, 120, 215)
    draw.ellipse([2, 2, size - 2, size - 2], fill=color)
    draw.rectangle([28, 10, 38, 46], fill="white")
    draw.rectangle([16, 46, 38, 54], fill="white")
    draw.ellipse([16, 36, 28, 54], fill=color)
    return img

def _set_icon(holder: list, active: bool):
    if holder[0]:
        holder[0].icon = _make_image(active)

def _on_quit(icon, _):
    icon.stop()
    os.kill(os.getpid(), 9)

# ─── MAIN ────────────────────────────────────────────────────────────────────
def main():
    icon_holder = [None]

    menu = pystray.Menu(
        pystray.MenuItem("Jarvis — Say 'Hey Jarvis' to activate", None, enabled=False),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit Jarvis", _on_quit),
    )
    icon = pystray.Icon("Jarvis", _make_image(False), "Jarvis — Listening", menu)
    icon_holder[0] = icon

    t = threading.Thread(target=wake_word_loop, args=(icon_holder,), daemon=True)
    t.start()

    speak("Jarvis ready. Say Hey Jarvis to wake me.")
    icon.run()

if __name__ == "__main__":
    main()
