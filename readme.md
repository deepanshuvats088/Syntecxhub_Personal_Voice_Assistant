# Personal Voice Assistant 🎙️

A Python-based voice assistant that takes voice commands from the user, processes them, and responds back using text-to-speech. Built as part of my internship project.

---

## What it does

- Listens to your voice using the microphone
- Understands commands like searching the web, opening apps, telling time, etc.
- Speaks back the response using pyttsx3
- Handles errors gracefully (background noise, no internet, unclear speech)

---

## Technologies Used

- Python 3.14
- `SpeechRecognition` — converts voice to text using Google Speech API
- `pyttsx3` — text to speech (works offline)
- `sounddevice` + `numpy` — microphone input (used instead of PyAudio since PyAudio doesn't support Python 3.14 yet)
- `webbrowser` — opens browser for search/youtube/wikipedia
- `datetime`, `os`, `platform` — built-in Python libraries

---

## Project Structure

```
voice-assistant/
├── assistant.py       # main file with all the logic
├── requirements.txt   # dependencies
└── README.md
```

---

## How to Run

**1. Clone the repo**
```bash
git clone https://github.com/deepanshuvats088/voice-assistant.git
cd voice-assistant
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Run**
```bash
python assistant.py
```

> Note: Make sure your microphone is connected and working before running.

---

## Dependencies

```
SpeechRecognition
pyttsx3
sounddevice
numpy
```

Install all at once:
```bash
pip install SpeechRecognition pyttsx3 sounddevice numpy
```

---

## Supported Commands

| Voice Command | Action |
|---|---|
| "What time is it?" | Tells the current time |
| "What is today's date?" | Tells today's date |
| "Search for machine learning" | Opens Google search |
| "Play lofi music" | Searches on YouTube |
| "Open Notepad" | Launches Notepad |
| "Open Calculator" | Launches Calculator |
| "Tell me a joke" | Tells a programming joke |
| "Weather in Vadodara" | Opens Google weather |
| "Who is APJ Abdul Kalam" | Opens Wikipedia |
| "What is artificial intelligence" | Opens Wikipedia |
| "Hello" / "Hi" | Greets based on time of day |
| "Help" | Lists what the assistant can do |
| "Exit" / "Goodbye" | Closes the program |

---

## How it works internally

The assistant follows a simple pipeline:

```
Microphone → sounddevice records audio
           → SpeechRecognition converts to text
           → match_command() checks keywords
           → correct handler function runs
           → pyttsx3 speaks the response
```

All commands are stored in a `COMMAND_RULES` list — each entry has a list of trigger keywords and the function to call. This makes it easy to add new commands later.

---

## Error Handling

- If no speech is detected → skips and listens again
- If audio is unclear → prints a message and retries
- If Google API is unavailable → shows error and continues
- If an app fails to open → catches the exception and informs the user
- Unknown commands → assistant says it didn't understand and suggests typing "help"

---

## Note on PyAudio

PyAudio doesn't have a pre-built wheel for Python 3.14 yet and requires Microsoft C++ Build Tools to compile from source. To avoid this, I used `sounddevice` which works out of the box on Python 3.14 and gives the same functionality.

---

## Future Improvements

- Add offline speech recognition using Vosk
- Add a wake word like "Hey Assistant" so it always listens in background
- Add Spotify / music player integration
- Build a simple GUI using tkinter

---

## Author

Made by Deepanshu — Internship Project