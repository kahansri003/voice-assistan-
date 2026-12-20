"""
Voice-Controlled Desktop Assistant
==================================
Opens apps and websites, answers simple queries, tells time/date/jokes,
searches Wikipedia and Google, takes notes, and takes screenshots.

SETUP
-----
1. Install Python 3.9+ 
2. Install packages:
       pip install SpeechRecognition pyttsx3 wikipedia pyjokes pyautogui
   PyAudio (needed for microphone):
       Windows : pip install pyaudio
       Linux   : sudo apt install portaudio19-dev python3-pyaudio
                 (also: sudo apt install espeak)
       macOS   : brew install portaudio && pip install pyaudio
3. Run:
       python voice_assistant.py

NOTE: Speech recognition uses Google's free web API, so internet is required.
Say "exit" or "stop" to quit.
"""

import datetime
import os
import platform
import subprocess
import sys
import webbrowser

try:
    import pyttsx3
except (ImportError, OSError, RuntimeError):
    pyttsx3 = None

try:
    import speech_recognition as sr
except (ImportError, OSError):
    sr = None

try:
    import wikipedia
except ImportError:
    wikipedia = None

try:
    import pyjokes
except ImportError:
    pyjokes = None

try:
    import pyautogui
except (ImportError, KeyError, OSError):
    # Desktop automation may be unavailable in headless environments such as Docker.
    pyautogui = None


ASSISTANT_NAME = "Jarvis"
SYSTEM = platform.system()  # "Windows", "Darwin" (macOS), or "Linux"

# ----------------------------------------------------------------------------
# Text-to-speech
# ----------------------------------------------------------------------------
try:
    engine = pyttsx3.init() if pyttsx3 is not None else None
    if engine is not None:
        engine.setProperty("rate", 175)
        voices = engine.getProperty("voices")
        if voices:
            engine.setProperty("voice", voices[0].id)
except (OSError, RuntimeError, ValueError):
    engine = None


def speak(text: str) -> None:
    """Speak and print the given text."""
    print(f"{ASSISTANT_NAME}: {text}")
    if engine is not None:
        engine.say(text)
        engine.runAndWait()


# ----------------------------------------------------------------------------
# Speech-to-text
# ----------------------------------------------------------------------------
recognizer = sr.Recognizer() if sr is not None else None
if recognizer is not None:
    recognizer.pause_threshold = 0.8


def listen() -> str:
    """Listen from the microphone and return recognized text in lowercase."""
    if sr is None or recognizer is None:
        speak("Server microphone access is unavailable. Please use your browser microphone or type a command.")
        return ""
    try:
        with sr.Microphone() as source:
            print("Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = recognizer.listen(source, timeout=6, phrase_time_limit=8)
            except sr.WaitTimeoutError:
                return ""
    except (OSError, AttributeError):
        speak("Server microphone access is unavailable. Please use your browser microphone or type a command.")
        return ""

    try:
        print("Recognizing...")
        query = recognizer.recognize_google(audio, language="en-in")
        print(f"You: {query}")
        return query.lower()
    except sr.UnknownValueError:
        return ""
    except sr.RequestError:
        speak("Network error. Please check your internet connection.")
        return ""


# ----------------------------------------------------------------------------
# Opening apps (cross-platform)
# ----------------------------------------------------------------------------
APPS = {
    "notepad": {"Windows": "notepad", "Darwin": "TextEdit", "Linux": "gedit"},
    "calculator": {"Windows": "calc", "Darwin": "Calculator", "Linux": "gnome-calculator"},
    "paint": {"Windows": "mspaint", "Darwin": "Preview", "Linux": "pinta"},
    "command prompt": {"Windows": "cmd", "Darwin": "Terminal", "Linux": "gnome-terminal"},
    "terminal": {"Windows": "cmd", "Darwin": "Terminal", "Linux": "gnome-terminal"},
    "file explorer": {"Windows": "explorer", "Darwin": "Finder", "Linux": "nautilus"},
    "task manager": {"Windows": "taskmgr", "Darwin": "Activity Monitor", "Linux": "gnome-system-monitor"},
    "vs code": {"Windows": "code", "Darwin": "Visual Studio Code", "Linux": "code"},
    "chrome": {"Windows": "chrome", "Darwin": "Google Chrome", "Linux": "google-chrome"},
    "word": {"Windows": "winword", "Darwin": "Microsoft Word", "Linux": "libreoffice --writer"},
    "excel": {"Windows": "excel", "Darwin": "Microsoft Excel", "Linux": "libreoffice --calc"},
}


def open_app(app_name: str) -> bool:
    """Try to open a desktop application. Returns True on success."""
    entry = APPS.get(app_name)
    if not entry:
        return False
    command = entry.get(SYSTEM)
    if not command:
        return False

    try:
        if SYSTEM == "Windows":
            if app_name == "notepad":
                subprocess.Popen(["notepad.exe"], shell=False)
            elif os.path.isfile(command):
                subprocess.Popen([command], shell=False)
            else:
                subprocess.Popen(command, shell=True)
        elif SYSTEM == "Darwin":
            subprocess.Popen(["open", "-a", command])
        else:
            subprocess.Popen(command.split())
        return True
    except Exception as err:
        print(f"Could not open {app_name}: {err}")
        return False


WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "linkedin": "https://www.linkedin.com",
    "naukri": "https://www.naukri.com",
    "stack overflow": "https://stackoverflow.com",
    "whatsapp": "https://web.whatsapp.com",
    "maps": "https://maps.google.com",
}


# ----------------------------------------------------------------------------
# Feature helpers
# ----------------------------------------------------------------------------
def greet() -> None:
    hour = datetime.datetime.now().hour
    if hour < 12:
        greeting = "Good morning"
    elif hour < 17:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"
    speak(f"{greeting}! I am {ASSISTANT_NAME}, your desktop assistant. How can I help you?")


def tell_time() -> None:
    now = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The time is {now}")


def tell_date() -> None:
    today = datetime.datetime.now().strftime("%A, %d %B %Y")
    speak(f"Today is {today}")


def search_wikipedia(query: str) -> None:
    if wikipedia is None:
        speak("Wikipedia module is not installed.")
        return
    speak("Searching Wikipedia...")
    try:
        result = wikipedia.summary(query, sentences=2)
        speak("According to Wikipedia")
        speak(result)
    except wikipedia.exceptions.DisambiguationError:
        speak("That topic is too broad. Please be more specific.")
    except wikipedia.exceptions.PageError:
        speak("I could not find anything on that topic.")
    except Exception:
        speak("Sorry, something went wrong while searching.")


def google_search(query: str) -> None:
    speak(f"Searching Google for {query}")
    webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")


def play_on_youtube(query: str) -> None:
    speak(f"Searching YouTube for {query}")
    webbrowser.open(f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}")


def take_note() -> None:
    speak("What should I write down?")
    note = listen()
    if not note:
        speak("I did not catch that.")
        return
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    with open("notes.txt", "a", encoding="utf-8") as file:
        file.write(f"[{timestamp}] {note}\n")
    speak("Note saved.")


def read_notes() -> None:
    if not os.path.exists("notes.txt"):
        speak("You have no notes yet.")
        return
    with open("notes.txt", "r", encoding="utf-8") as file:
        lines = file.readlines()[-5:]  # last 5 notes
    if not lines:
        speak("You have no notes yet.")
        return
    speak("Here are your latest notes.")
    for line in lines:
        speak(line.strip())


def take_screenshot() -> None:
    if pyautogui is None:
        speak("Screenshot module is not installed.")
        return
    filename = datetime.datetime.now().strftime("screenshot_%Y%m%d_%H%M%S.png")
    pyautogui.screenshot().save(filename)
    speak(f"Screenshot saved as {filename}")


def tell_joke() -> None:
    if pyjokes:
        speak(pyjokes.get_joke())
    else:
        speak("Why do programmers prefer dark mode? Because light attracts bugs!")


def simple_math(query: str) -> bool:
    """Handle simple spoken math such as 'calculate 12 plus 8'."""
    expression = (
        query.replace("calculate", "")
        .replace("what is", "")
        .replace("plus", "+")
        .replace("minus", "-")
        .replace("times", "*")
        .replace("multiplied by", "*")
        .replace("divided by", "/")
        .replace("into", "*")
        .strip()
    )
    allowed = set("0123456789+-*/.() ")
    if not expression or not set(expression) <= allowed:
        return False
    try:
        result = eval(expression, {"__builtins__": {}}, {})  # safe: only digits/operators allowed
        speak(f"The answer is {round(result, 4)}")
        return True
    except Exception:
        return False


def system_action(action: str) -> None:
    """Lock, shutdown, or restart. Asks for confirmation first."""
    speak(f"Are you sure you want to {action}? Say yes or no.")
    answer = listen()
    if "yes" not in answer:
        speak("Cancelled.")
        return

    commands = {
        "Windows": {
            "shutdown": "shutdown /s /t 5",
            "restart": "shutdown /r /t 5",
            "lock": "rundll32.exe user32.dll,LockWorkStation",
        },
        "Darwin": {
            "shutdown": "osascript -e 'tell app \"System Events\" to shut down'",
            "restart": "osascript -e 'tell app \"System Events\" to restart'",
            "lock": "pmset displaysleepnow",
        },
        "Linux": {
            "shutdown": "shutdown now",
            "restart": "reboot",
            "lock": "loginctl lock-session",
        },
    }
    command = commands.get(SYSTEM, {}).get(action)
    if command:
        speak(f"Okay, performing {action}.")
        os.system(command)
    else:
        speak("That action is not supported on your system.")


def show_help() -> None:
    speak(
        "You can say: open notepad, open youtube, what is the time, what is the date, "
        "search Wikipedia for Python, search Google for jobs, play song on YouTube, "
        "take a note, read my notes, take a screenshot, tell me a joke, "
        "calculate 12 plus 8, lock computer, or exit."
    )


# ----------------------------------------------------------------------------
# Command handling
# ----------------------------------------------------------------------------
def handle_command(query: str) -> bool:
    """Process one command. Returns False when the assistant should quit."""
    if not query:
        return True

    # --- Exit ---
    if any(word in query for word in ("exit", "stop", "quit", "goodbye", "bye")):
        speak("Goodbye! Have a great day.")
        return False

    # --- Greetings ---
    if any(query.startswith(g) for g in ("hello", "hi ", "hey")) or query in ("hi", "hey"):
        speak("Hello! How can I help you?")

    elif "your name" in query:
        speak(f"My name is {ASSISTANT_NAME}, your voice assistant.")

    elif "how are you" in query:
        speak("I am doing great, thank you for asking!")

    elif "help" in query or "what can you do" in query:
        show_help()

    # --- Time and date ---
    elif "time" in query:
        tell_time()

    elif "date" in query or "today" in query or "day is it" in query:
        tell_date()

    # --- Search ---
    elif "wikipedia" in query:
        topic = query.replace("search", "").replace("wikipedia", "").replace("for", "").strip()
        if topic:
            search_wikipedia(topic)
        else:
            speak("What should I search on Wikipedia?")
            topic = listen()
            if topic:
                search_wikipedia(topic)

    elif "youtube" in query and any(w in query for w in ("play", "search")):
        topic = (
            query.replace("play", "").replace("search", "")
            .replace("on youtube", "").replace("youtube", "").replace("for", "").strip()
        )
        play_on_youtube(topic if topic else "trending")

    elif "google" in query and "search" in query:
        topic = query.replace("search", "").replace("google", "").replace("for", "").strip()
        google_search(topic if topic else "python projects")

    elif query.startswith("search "):
        google_search(query.replace("search", "", 1).strip())

    # --- Open apps / websites ---
    elif query.startswith("open "):
        target = query.replace("open", "", 1).strip()
        if target.startswith("the "):
            target = target.replace("the ", "", 1).strip()
        target_aliases = {
            "note pad": "notepad",
            "notepad app": "notepad",
            "calculator app": "calculator",
        }
        target = target_aliases.get(target, target)
        if target in WEBSITES:
            speak(f"Opening {target}")
            webbrowser.open(WEBSITES[target])
        elif open_app(target):
            speak(f"Opening {target}")
        else:
            speak(f"Sorry, I don't know how to open {target}.")

    # --- Notes ---
    elif "take a note" in query or "write a note" in query or "make a note" in query:
        take_note()

    elif "read" in query and "note" in query:
        read_notes()

    # --- Utilities ---
    elif "screenshot" in query:
        take_screenshot()

    elif "joke" in query:
        tell_joke()

    elif "calculate" in query or "what is" in query:
        if not simple_math(query):
            topic = query.replace("what is", "").replace("calculate", "").strip()
            if topic:
                search_wikipedia(topic)

    # --- System control ---
    elif "lock" in query and "computer" in query:
        system_action("lock")
    elif "shutdown" in query or "shut down" in query:
        system_action("shutdown")
    elif "restart" in query:
        system_action("restart")

    else:
        speak("I did not understand that. Say help to hear what I can do.")

    return True


# ----------------------------------------------------------------------------
# Main loop
# ----------------------------------------------------------------------------
def main() -> None:
    try:
        greet()
        running = True
        while running:
            query = listen()
            running = handle_command(query)
    except KeyboardInterrupt:
        print("\nStopped by user.")
        sys.exit(0)
    except OSError:
        print("Microphone not found. Please connect a microphone and try again.")
        sys.exit(1)


if __name__ == "__main__":
    main()
