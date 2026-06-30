"""
Personal Voice Assistant
========================
Listens for voice commands, maps them to actions, and responds via TTS.
Uses sounddevice instead of PyAudio (works on Python 3.14+)
"""

import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import subprocess
import platform
import sys
import os
import io
import numpy as np
import sounddevice as sd


# ─────────────────────────────────────────────
#  1. TEXT-TO-SPEECH ENGINE SETUP
# ─────────────────────────────────────────────

def init_tts_engine():
    """Initialize and configure the pyttsx3 TTS engine."""
    engine = pyttsx3.init()
    voices = engine.getProperty("voices")

    # Try to pick a clear female/male voice (index 0 = default)
    engine.setProperty("voice", voices[0].id)
    engine.setProperty("rate", 165)      # words per minute (default ~200)
    engine.setProperty("volume", 1.0)    # 0.0 – 1.0
    return engine


def speak(engine, text: str):
    """Convert text to speech and print it to the console."""
    print(f"\n🤖 Assistant: {text}")
    engine.say(text)
    engine.runAndWait()


# ─────────────────────────────────────────────
#  2. SPEECH-TO-TEXT (MICROPHONE INPUT)
# ─────────────────────────────────────────────

def listen(recognizer: sr.Recognizer, timeout: int = 5) -> str | None:
    """
    Capture one utterance using sounddevice (works on Python 3.14+).
    Returns recognised text string or None on failure.
    """
    SAMPLE_RATE = 16000
    DURATION    = 5        # seconds to record

    print("\n🎤 Listening… (speak now)")
    try:
        # Record audio using sounddevice
        recording = sd.rec(
            int(DURATION * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="int16"
        )
        sd.wait()  # Wait until recording is finished

        # Convert numpy array → bytes → AudioData
        audio_bytes = recording.tobytes()
        audio_data  = sr.AudioData(audio_bytes, SAMPLE_RATE, 2)  # 2 bytes per sample (int16)

    except Exception as e:
        print(f"⚠️  Microphone error: {e}")
        return None

    # Try Google Web Speech API
    try:
        text = recognizer.recognize_google(audio_data)
        print(f"🗣️  You said: {text}")
        return text.lower()
    except sr.UnknownValueError:
        print("⚠️  Could not understand audio. Please speak clearly.")
        return None
    except sr.RequestError as e:
        print(f"⚠️  Google API unavailable: {e}")
        return None


# ─────────────────────────────────────────────
#  3. ACTION HANDLERS
# ─────────────────────────────────────────────

def action_tell_time(engine, _command: str):
    now = datetime.datetime.now()
    time_str = now.strftime("%I:%M %p")
    speak(engine, f"The current time is {time_str}.")


def action_tell_date(engine, _command: str):
    today = datetime.date.today()
    date_str = today.strftime("%A, %B %d, %Y")
    speak(engine, f"Today is {date_str}.")


def action_search_web(engine, command: str):
    # Extract query after trigger word
    for kw in ["search for", "search", "google", "look up"]:
        if kw in command:
            query = command.split(kw, 1)[-1].strip()
            break
    else:
        query = command

    if not query:
        speak(engine, "What would you like me to search for?")
        return

    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    speak(engine, f"Searching for {query}.")
    webbrowser.open(url)


def action_open_youtube(engine, command: str):
    for kw in ["play", "youtube"]:
        if kw in command:
            query = command.replace(kw, "").strip()
            break
    else:
        query = ""

    if query:
        url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        speak(engine, f"Opening YouTube for {query}.")
    else:
        url = "https://www.youtube.com"
        speak(engine, "Opening YouTube.")
    webbrowser.open(url)


def action_open_app(engine, command: str):
    """Open common desktop applications (cross-platform)."""
    app_map = {
        "notepad":    {"win": "notepad",          "darwin": "open -a TextEdit",   "linux": "gedit"},
        "calculator": {"win": "calc",             "darwin": "open -a Calculator", "linux": "gnome-calculator"},
        "browser":    {"win": "start chrome",     "darwin": "open -a Safari",     "linux": "xdg-open https://"},
        "file manager":{"win":"explorer",         "darwin": "open ~",             "linux": "nautilus"},
        "terminal":   {"win": "start cmd",        "darwin": "open -a Terminal",   "linux": "gnome-terminal"},
    }

    system = platform.system().lower()
    key = "win" if system == "windows" else ("darwin" if system == "darwin" else "linux")

    for app_name, commands in app_map.items():
        if app_name in command:
            try:
                os.system(commands[key])
                speak(engine, f"Opening {app_name}.")
            except Exception as e:
                speak(engine, f"Sorry, I couldn't open {app_name}. {e}")
            return

    speak(engine, "I'm not sure which app to open. Try 'open notepad' or 'open calculator'.")


def action_tell_joke(engine, _command: str):
    jokes = [
        "Why do programmers prefer dark mode? Because light attracts bugs!",
        "Why did the developer go broke? Because he used up all his cache.",
        "A SQL query walks into a bar, walks up to two tables and asks… Can I join you?",
        "Why do Java developers wear glasses? Because they don't C sharp!",
    ]
    import random
    speak(engine, random.choice(jokes))


def action_greet(engine, _command: str):
    hour = datetime.datetime.now().hour
    if hour < 12:
        speak(engine, "Good morning! How can I assist you today?")
    elif hour < 17:
        speak(engine, "Good afternoon! How can I help you?")
    else:
        speak(engine, "Good evening! What can I do for you?")


def action_weather(engine, command: str):
    """Open weather search in browser (no API key needed)."""
    city = ""
    for kw in ["weather in", "weather for", "weather"]:
        if kw in command:
            city = command.split(kw, 1)[-1].strip()
            break
    query = f"weather {city}".strip()
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    speak(engine, f"Looking up {query} for you.")
    webbrowser.open(url)


def action_wikipedia(engine, command: str):
    for kw in ["wikipedia", "who is", "what is", "tell me about"]:
        if kw in command:
            topic = command.split(kw, 1)[-1].strip()
            break
    else:
        topic = command

    if not topic:
        speak(engine, "What topic should I look up on Wikipedia?")
        return

    url = f"https://en.wikipedia.org/wiki/{topic.replace(' ', '_')}"
    speak(engine, f"Opening Wikipedia for {topic}.")
    webbrowser.open(url)


def action_exit(engine, _command: str):
    speak(engine, "Goodbye! Have a wonderful day.")
    sys.exit(0)


def action_help(engine, _command: str):
    speak(engine, (
        "Here are some things I can do: "
        "tell the time or date, "
        "search Google, "
        "open YouTube, "
        "open apps like Notepad or Calculator, "
        "tell a joke, "
        "look up the weather, "
        "search Wikipedia, "
        "or say goodbye to exit."
    ))


# ─────────────────────────────────────────────
#  4. COMMAND → ACTION RULE MAP
# ─────────────────────────────────────────────

# Each entry: (list_of_trigger_keywords, handler_function)
COMMAND_RULES = [
    (["what time",  "current time",  "tell me the time", "what's the time"],     action_tell_time),
    (["what date",  "today's date",  "current date",     "what day is it"],       action_tell_date),
    (["search for", "search",        "google",           "look up"],              action_search_web),
    (["play",       "youtube"],                                                    action_open_youtube),
    (["open",       "launch",        "start"],                                    action_open_app),
    (["joke",       "make me laugh", "funny"],                                    action_tell_joke),
    (["hello",      "hi",            "hey",              "good morning",
      "good afternoon", "good evening"],                                          action_greet),
    (["weather"],                                                                  action_weather),
    (["wikipedia",  "who is",        "what is",          "tell me about"],        action_wikipedia),
    (["exit",       "quit",          "goodbye",          "bye",  "stop"],         action_exit),
    (["help",       "what can you do", "commands"],                               action_help),
]


def match_command(command: str):
    """Return the handler function for the best-matching rule, or None."""
    for keywords, handler in COMMAND_RULES:
        for kw in keywords:
            if kw in command:
                return handler
    return None


# ─────────────────────────────────────────────
#  5. MAIN LOOP
# ─────────────────────────────────────────────

def main():
    print("=" * 55)
    print("       🎙️  Personal Voice Assistant  🎙️")
    print("=" * 55)
    print("Say 'help' to hear available commands.")
    print("Say 'exit' / 'goodbye' to quit.\n")

    engine = init_tts_engine()
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300          # mic sensitivity
    recognizer.dynamic_energy_threshold = True  # auto-adjust

    speak(engine, "Hello! I am your personal voice assistant. How can I help you?")

    while True:
        command = listen(recognizer)

        if command is None:
            # Nothing heard – give the user a gentle nudge every few cycles
            continue

        handler = match_command(command)

        if handler:
            try:
                handler(engine, command)
            except Exception as err:
                speak(engine, f"Sorry, something went wrong: {err}")
                print(f"❌ Error in handler: {err}")
        else:
            speak(engine, (
                f"I heard '{command}' but I'm not sure how to handle that. "
                "Say 'help' to hear what I can do."
            ))


if __name__ == "__main__":
    main()