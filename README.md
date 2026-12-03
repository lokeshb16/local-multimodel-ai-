# KAAL — Local Multimodal AI Assistant

KAAL is a local, multimodal AI assistant for Windows that combines **voice interaction** (wake-word detection + speech-to-text), **local LLM reasoning** (via Ollama), **real-time hand gesture tracking** (MediaPipe + OpenCV), and a **3D web avatar HUD** (FastAPI + WebSockets).

---

## Features

- **Wake-Word & Speech-to-Text (`faster-whisper`)**: Continuously listens for the wake word `"KAAL"` (and common phonetic variants) and transcribes spoken commands locally.
- **Local LLM (`Ollama` + `llama3.2:3b`)**: Processes queries locally via Ollama's OpenAI-compatible API (`http://localhost:11434/v1`) with concise, bilingual (English / Devanagari Hindi) responses.
- **System Automation (`core/actions.py`)**: Executes local system commands before falling back to the LLM.
- **Real-Time Hand Gesture Tracking (`vision/gesture_tracker.py`)**: Uses MediaPipe's `HandLandmarker` (`hand_landmarker.task`) and OpenCV to detect hand gestures from your webcam.
- **3D Web Avatar UI (`ui/web/index.html`)**: Served via FastAPI & Uvicorn on `http://127.0.0.1:8080/static/index.html` with live WebSocket state updates (`IDLE`, `LISTENING`, `THINKING`, `SPEAKING`).

---

## Project Structure

```text
local_multimodal_ai/
├── main.py                  # Entry point: FastAPI server, wake-word loop, and webcam tracker
├── requirements.txt         # Python dependencies
├── hand_landmarker.task     # MediaPipe hand landmarker model
├── core/
│   ├── actions.py           # Local system command execution
│   ├── llm_engine.py        # Ollama client (llama3.2:3b)
│   ├── stt_engine.py        # Speech-to-text using faster-whisper & sounddevice
│   └── tts_engine.py        # Text-to-speech engine
├── vision/
│   └── gesture_tracker.py   # OpenCV + MediaPipe hand gesture detector
└── ui/
    ├── avatar.py            # Avatar helpers
    └── web/
        ├── index.html       # 3D Web Avatar & HUD
        └── models/
            └── avatar.glb   # 3D avatar model
```

---

## Prerequisites

1. **Python 3.10+** (Windows)
2. **Ollama** installed and running locally with the `llama3.2:3b` model pulled:
   ```cmd
   ollama pull llama3.2:3b
   ```
3. **Webcam & Microphone** connected for gesture tracking and voice input.

---

## Setup & Installation

1. **Clone the repository**:
   ```cmd
   git clone https://github.com/lokeshb16/local-multimodel-ai-.git
   cd local-multimodel-ai-
   ```

2. **Create and activate a virtual environment**:
   ```cmd
   python -m venv venv
   venv\Scripts\activate.bat
   ```
   *(In PowerShell, use `.\venv\Scripts\Activate.ps1`.)*

3. **Install dependencies**:
   ```cmd
   pip install -r requirements.txt
   ```

---

## Running the Project

Make sure Ollama is running, then start the application from the project root:

```cmd
venv\Scripts\activate.bat
python main.py
```

What happens on startup:
1. Starts the **FastAPI / Uvicorn** server on `http://127.0.0.1:8080`.
2. Opens the **3D Web Avatar UI** in your default browser.
3. Launches the **"KAAL Vision Tracker"** OpenCV webcam window.
4. Begins listening for the wake word **`KAAL`**.

---

## Usage

- **Voice**: Say **"KAAL"** (or **"Hey KAAL"**) followed by your command or question.
- **Quit**: Press **`q`** in the **"KAAL Vision Tracker"** OpenCV window to shut down cleanly.
