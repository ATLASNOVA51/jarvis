# J.A.R.V.I.S — AI Voice Assistant for Windows

> Developed by [ALIREZA AMIRI](https://www.instagram.com/aliqw57_/)

J.A.R.V.I.S is a real-time voice AI assistant for Windows, powered by Google **Gemini 2.5 Flash**. It processes voice input, understands context, and executes system actions — all through natural conversation.

## Features

- **🎤 Real-Time Voice** — Speak naturally, JARVIS responds with a realistic AI voice
- **📱 WhatsApp Integration** — Send messages hands-free via WhatsApp Desktop/Web
- **🎵 Music & Media** — Play songs on YouTube, Spotify, or Apple Music
- **📅 Calendar & Reminders** — Read, add, and delete Windows Calendar events and reminders
- **🌤 Weather** — Get instant weather updates for any location
- **📊 YouTube Analytics** — Channel stats, subscriber growth, and video performance reports
- **🖥 Screen Vision** — Analyze your active window with AI (errors, text, UI elements)
- **💾 Persistent Memory** — Remembers your preferences, contacts, and important info
- **🔍 Web Control** — Search Google, open URLs, play YouTube videos
- **⚡️ System Control** — Open apps, run commands, check CPU/RAM/battery stats
- **🎨 Custom UI** — Full-screen animated cyberpunk interface with particle effects
- **🎮 Customizable Voice** — Choose from 7 Gemini voices (Charon, Puck, Aoede, Kore, Fenrir, Leda, Orus, Zephyr)

## Requirements

- **Windows 10/11**
- **Python 3.12+**
- **Gemini API Key** — Get one at [Google AI Studio](https://aistudio.google.com/apikey)
- **Microphone & Speakers**
- **PortAudio** (for audio input/output)

## Installation

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up your API key

Create `config/api_keys.json`:

```json
{
  "gemini_api_key": "YOUR_GEMINI_API_KEY",
  "voice": "Charon",
  "youtube_api_key": "",
  "youtube_channel_handle": ""
}
```

Or launch the app — a setup window will appear on first run.

### 3. Run

```bash
python main.py
```

Or if `python` is not found, try:

```bash
py main.py
```

## Usage

### Voice Commands

Say **"Jarvis"** to activate, then speak naturally:

| You Say | JARVIS Does |
|---------|-------------|
| "Open Spotify" | Opens Spotify app |
| "What's the battery status?" | Shows battery %, CPU, RAM |
| "What's the weather like?" | Weather summary for your location |
| "Send a message to Mom: I'm on my way" | Opens WhatsApp and sends the message |
| "Play Blinding Lights on YouTube" | Searches and plays the video |
| "What's on my calendar today?" | Reads today's calendar events |
| "Remind me to call John at 5 PM" | Creates a Windows reminder |
| "What's on my screen?" | Captures and analyzes the active window |
| "How are my YouTube stats?" | Channel analytics report |
| "List files on Desktop" | Runs shell command |
| "Remember my name is Ali" | Saves to persistent memory |
| "Forget that" | Deletes a memory entry |

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `F4` / `Ctrl+M` | Toggle mute |
| `F5` | Toggle pause/resume |
| `F11` / `Ctrl+F` | Toggle fullscreen |
| `Escape` | Shutdown |

## Configuration

Access the settings panel from the **SYSTEM SETTINGS** button in the top-left corner:

- **API Settings** — Gemini API key, YouTube API key, channel handle
- **Voice** — Select from 7 AI voices
- **SFX** — Toggle sound effects
- **FX Level** — Volume slider

## Project Structure

```
├── actions/            # Tool implementations
│   ├── browser.py      # Web control
│   ├── calendar.py     # Windows Calendar integration
│   ├── media.py        # Music & video playback
│   ├── screen_vision.py # Screen capture & AI analysis
│   ├── weather.py      # Weather data
│   ├── whatsapp.py     # WhatsApp messaging
│   ├── youtube_stats.py # YouTube analytics
│   └── ...
├── config/             # API keys (gitignored)
├── core/               # System prompt
├── helpers/            # macOS helper scripts (legacy)
├── memory/             # Persistent memory (gitignored)
├── Fonts/              # UI fonts
├── Icon/               # Social media icons
├── SFX/                # Sound effects
├── app_config.py       # Config manager
├── main.py             # Entry point
└── ui.py               # Tkinter UI
```

## Credits

- **Developer:** [ALIREZA AMIRI](https://www.instagram.com/aliqw57_/)
- **Powered by:** Google Gemini 2.5 Flash
- **License:** MIT
