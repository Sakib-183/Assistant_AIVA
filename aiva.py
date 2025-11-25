import speech_recognition as sr
import pyttsx3
import pywhatkit
import webbrowser
import os
from AppOpener import open as open_app
import difflib
import subprocess
import datetime
import random
import time
import atexit
import warnings
from pywinauto import Desktop
import pyjokes
from dotenv import load_dotenv
import google.generativeai as genai
from gtts import gTTS
import pygame
import tempfile, uuid

# ---- Ignore warnings ----
warnings.filterwarnings("ignore")

# ---- Load API key for Gemini AI ----
dotenv_path = os.path.join(os.path.dirname(__file__), "key.env")
load_dotenv(dotenv_path)
api_key = os.getenv("GEN_API_KEY")
print("Loaded API key:", bool(api_key))
genai.configure(api_key=api_key)

# ---- Initialize pyttsx3 for offline TTS ----
def init_engine():
    engine = pyttsx3.init(driverName="sapi5")
    voices = engine.getProperty('voices')
    if len(voices) > 1:
        engine.setProperty('voice', voices[1].id)
    engine.setProperty('rate', 150)
    return engine

engine = init_engine()

# ---- Safe exit for TTS ----
def safe_exit():
    try:
        engine.stop()
    except:
        pass

atexit.register(safe_exit)

# ---- Speak function (multilingual) ----
def say(text, lang="en"):
    """
    Convert text to speech. Uses gTTS for multilingual TTS.
    """
    print(f"Assistant says ({lang}): {text}")
    try:
        tts = gTTS(text=text, lang=lang)
        tmpfile = f"{tempfile.gettempdir()}/{uuid.uuid4().hex}.mp3"
        tts.save(tmpfile)

        pygame.mixer.init()
        pygame.mixer.music.load(tmpfile)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            continue
        pygame.mixer.quit()
        os.remove(tmpfile)
    except Exception as e:
        print("TTS error:", e)
        # fallback offline TTS
        engine.say(text)
        engine.runAndWait()

# ---- Listen function ----
def listen(timeout=5):
    """
    Capture voice input and return recognized text with language.
    """
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening…")
        r.adjust_for_ambient_noise(source, 0.5)
        try:
            audio = r.listen(source, timeout=timeout)
        except sr.WaitTimeoutError:
            return None, "en"
    try:
        command = r.recognize_google(audio, language='en-US')
        print(f"You said (English): {command}")
        return command.lower(), "en"
    except sr.UnknownValueError:
        try:
            command = r.recognize_google(audio, language='bn-BD')
            print(f"You said (Bangla): {command}")
            return command.lower(), "bn"
        except:
            return None, "en"


    # command = input("Type your command: ")
    # if command.strip() == "":
    #     return None, "en"
    # return command.lower(), "en"

# ---- Gemini AI response ----
def ai_response(prompt, user_lang="en"):

    try:
        model = genai.GenerativeModel("models/gemini-2.5-flash")
        prompt_with_instruction = f"Reply in {'Bangla' if user_lang=='bn' else 'English'}: {prompt}"
        response = model.generate_content(prompt_with_instruction)
        return response.text
    except Exception as e:
        print("AI error:", e)
        return "Sorry, I could not generate an answer."

# ---- Open software ----
def open_software(name):

    possible_desktops = [
        os.path.join(os.path.expanduser("~"), "Desktop"),
        os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop")
    ]
    desktop = None
    for d in possible_desktops:
        if os.path.exists(d):
            desktop = d
            break

    desktop_apps = []
    if desktop:
        desktop_apps = [f for f in os.listdir(desktop) if f.endswith(".lnk")]

    matches = difflib.get_close_matches(
        name.lower(),
        [f.lower().replace(".lnk", "") for f in desktop_apps],
        n=1, cutoff=0.5
    )

    if matches:
        for s in desktop_apps:
            if s.lower().startswith(matches[0]):
                target = os.path.join(desktop, s)
                try:
                    os.startfile(target)
                    say(f"Opening {s.replace('.lnk','')}")
                    return
                except:
                    say(f"Failed to open {s.replace('.lnk','')}")
                    return
    try:
        open_app(name)
        say(f"Opening {name}")
        return
    except:
        say(f"Sorry, I could not find {name}")

# ---- Close software ----
def close_software(name):

    # Handle File Explorer separately
    if name.lower() in ["this pc", "file explorer", "this"]:
        close_file_explorer()
        return

    processes = {
        "chrome": "chrome.exe",
        "edge": "msedge.exe",
        "firefox": "firefox.exe",
        "notepad": "notepad.exe",
        "word": "WINWORD.EXE",
        "excel": "EXCEL.EXE",
        "powerpoint": "POWERPNT.EXE",
        "vlc": "vlc.exe",
        "spotify": "spotify.exe",
        "python": "python.exe",
        "youtube": "chrome.exe",
        "calculator": "Calculator.exe",
        "WhatsApp": "WhatsApp.exe"
    }

    exe_name = None
    for key, val in processes.items():
        if key.lower() in name.lower():
            exe_name = val
            break

    if not exe_name:
        say(f"Could not find process for {name}")
        return

    subprocess.call(f'taskkill /f /im {exe_name}', shell=True)
    say(f"Closed {name}")

# ---- Close File Explorer properly ----
def close_file_explorer():

    try:
        windows = Desktop(backend="uia").windows(title_re=".*This PC.*|.*File Explorer.*")
        if not windows:
            say("No File Explorer window found")
            return
        for w in windows:
            w.close()
        say("Closed all File Explorer windows")
    except Exception as e:
        print(e)
        say("Could not close File Explorer windows")

# ---- Play YouTube ----
def play_youtube(query):
    try:
        pywhatkit.playonyt(query)
        say(f"Playing {query} on YouTube")
    except:
        say("Sorry, could not play that on YouTube.")

# ---- Open website ----
def open_website(url):
    try:
        if not url.startswith("http"):
            url = "https://" + url
        webbrowser.open(url)
        say(f"Opening {url}")
    except:
        say("Sorry, could not open the website.")



# ---- Popular websites mapping ----
popular_websites = {
    "youtube": "https://www.youtube.com",
    "facebook": "https://www.facebook.com",
    "google": "https://www.google.com",
    "twitter": "https://twitter.com",
    "instagram": "https://www.instagram.com",
    "gmail": "https://mail.google.com",
    "wikipedia": "https://www.wikipedia.org",
    "linkedin": "https://www.linkedin.com"
}

# ---- Open website function ----
def open_website_by_name(name):
    """
    Opens a website based on a short name or full URL.
    """
    name = name.lower().strip()
    url = popular_websites.get(name, None)

    # If not a popular website, assume it's a full URL
    if not url:
        if not name.startswith("http"):
            url = "https://" + name
        else:
            url = name

    try:
        webbrowser.open(url)
        say(f"Opening {name}")
    except:
        say(f"Sorry, could not open {name}")




# ---- Casual offline chat ----
def casual_chat(cmd, lang):
    responses = {
        "hello": ["Hi there!", "Hello! How are you?", "Hey! Good to hear from you!"],
        "how are you": ["I am fine, thank you!", "Doing great, how about you?", "I am your assistant, always ready!"],
        "tell me a joke": [pyjokes.get_joke(category="all")],
        "what is your name": ["I am Aiva, your personal assistant.", "You can call me Aiva."],
        "thank you": ["You're welcome!", "No problem!", "Anytime!"],
        "bye": ["Goodbye!", "See you later!", "Have a nice day!"]
    }
    if lang=="bn":
        translations = {
            "Hi there!": "হ্যালো!",
            "Hello! How are you?": "হ্যালো! আপনি কেমন আছেন?",
            "Hey! Good to hear from you!": "হেই! আপনার কথা শুনে ভালো লাগলো!",
            "I am fine, thank you!": "আমি ভালো আছি, ধন্যবাদ!",
            "Doing great, how about you?": "আমি ভালো আছি, আপনি কেমন আছেন?",
            "I am your assistant, always ready!": "আমি আপনার সহকারী, সবসময় প্রস্তুত!",
            "I am Aiva, your personal assistant.": "আমি আিভা, আপনার ব্যক্তিগত সহকারী।",
            "You can call me Aiva.": "আমাকে আিভা বলে ডাকতে পারেন।",
            "You're welcome!": "স্বাগতম!",
            "No problem!": "কোনো সমস্যা নেই!",
            "Anytime!": "যেকোনো সময়!",
            "Goodbye!": "বিদায়!",
            "See you later!": "পরে দেখা হবে!",
            "Have a nice day!": "শুভ দিন কাটুক!"
        }
        for key in responses:
            responses[key] = [translations.get(msg, msg) for msg in responses[key]]
    for key in responses:
        if key in cmd:
            return random.choice(responses[key])
    return None

# ---- Get Date & Time ----
def get_date_time(cmd, lang):
    now = datetime.datetime.now()
    if "time" in cmd:
        return f"The time is {now.strftime('%I:%M %p')}" if lang=="en" else f"এখন বাজে {now.strftime('%I:%M %p')}"
    elif "date" in cmd:
        return f"Today is {now.strftime('%A, %B %d, %Y')}" if lang=="en" else f"আজকের তারিখ {now.strftime('%A, %d %B, %Y')}"

# ---- Handle command function ----
def handle_command(cmd, lang):
    if not cmd:
        return

    cmd = cmd.lower().strip()

    # ---- First: Check for popular websites ----
    for site in popular_websites:
        if site in cmd:
            open_website_by_name(site)
            return

    # ---- Open website by URL ----
    if cmd.startswith("open website "):
        website_name = cmd.replace("open website", "", 1).strip()
        if website_name:
            open_website_by_name(website_name)
        return

    # ---- Play YouTube ----
    if cmd.startswith("play "):
        song = cmd.replace("play", "", 1).strip()
        if song:
            play_youtube(song)
        return

    # ---- Open software ----
    if cmd.startswith("open "):
        app_name = cmd.replace("open", "", 1).strip()
        if app_name:
            open_software(app_name)
        return

    # ---- Close software ----
    if cmd.startswith("close "):
        app_name = cmd.replace("close", "", 1).strip()
        if app_name:
            close_software(app_name)
        return
    
    # Exit assistant
    if any(w in cmd for w in ("stop", "exit", "quit")):
        say("Goodbye! Have a nice day.")
        return "exit"
    
    # ---- Date & Time ----
    response = get_date_time(cmd, lang)
    if not response:
        response = casual_chat(cmd, lang)
    if not response:
        response = ai_response(cmd, lang)

    say(response, lang=lang)
    
# ---- Main loop ----
if __name__ == "__main__":
    say("Hello! I am your personal assistant Aiva. How can I help you today?", lang="en")
    while True:
        command, lang = listen()
        if not command:
            time.sleep(1)
            continue
        result=handle_command(command, lang)
        if result == "exit":
            break