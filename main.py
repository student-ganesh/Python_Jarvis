import speech_recognition as sr
import webbrowser
import requests
import os
import tempfile
import time
import urllib.parse
from gtts import gTTS
import musicLib  
from dotenv import load_dotenv
import pygame


load_dotenv()
newsapi = os.getenv("NEWSAPI")

recognizer = sr.Recognizer()

# --- CONFIG ---

WAKE_WORD = "jay ganesh"
MAX_NEWS = 5  # how many headlines to read

def speak(text):
    """Speak using gTTS (plays via pygame)."""
    print(f"🗣 Speaking: {text}")
    try:
        # Save speech to temp file
        tts = gTTS(text=text, lang="en")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            temp_path = fp.name
            tts.save(temp_path)

        # Play audio with pygame
        pygame.mixer.init()
        pygame.mixer.music.load(temp_path)
        pygame.mixer.music.play()

        # Wait until finished
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        # Remove temp file
        os.remove(temp_path)

    except Exception as e:
        print(f"Error in speak: {e}")
# --- Command Processing ---
def processedCommand(command: str) -> bool:
    """Process the command after wake word and return True to continue, False to stop."""
    cmd = command.lower().strip()

    # Open YouTube
    if "youtube" in cmd:
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com")
        return True

    # Open Google
    if "google" in cmd:
        speak("Opening Google")
        webbrowser.open("https://www.google.com")
        return True

    # Play music using your library, fallback to YouTube search
    if cmd.startswith("play "):
        song_name = cmd[5:].strip()
        if not song_name:
            speak("Please say the song name after play.")
            return True

        # try your local mapping first
        try:
            url = musicLib.music.get(song_name)
        except Exception:
            url = None

        if url:
            speak(f"Playing {song_name}")
            webbrowser.open(url)
        else:
            speak(f"I couldn't find {song_name} in your library. Playing on YouTube.")
            query = urllib.parse.quote(song_name)
            webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
        return True

    # News (India headlines via NewsAPI)
    if "news" in cmd:
        try:
            r = requests.get(
                f"https://newsapi.org/v2/top-headlines",
                params={"country": "us","category": "technology", "apiKey": newsapi, "pageSize": MAX_NEWS},
                timeout=10
            )
            data = r.json()
            if data.get("status") != "ok":
                speak(f"Error fetching news: {data.get('message', 'Unknown error')}")
                return
            
            articles = data.get("articles", [])

            if not articles:
                speak("Sorry, there are no current technology news headlines.")
                
            else:
                news_text = "Here are the latest technology news headlines. "
                for i, article in enumerate(articles, start=1):
                    news_text += f"News {i}: {article['title']}. "
                speak(news_text)

        except Exception as e:
            speak(f"Could not fetch technology news due to {e}")

    # Stop / Exit
    if any(x in cmd for x in ["stop", "exit", "quit"]):
        speak("Stopping the program. Goodbye!")
        return False

    # Default echo
    speak(f"You said: {command}")
    time.sleep(0.2)
    return True

# --- Main ---
if __name__ == "__main__":
    speak("Initializing Project")

    # Wake word loop (say it once)
    while True:
        with sr.Microphone() as source:
            print(f"🎧 Listening for wake word '{WAKE_WORD}'...")
            recognizer.adjust_for_ambient_noise(source, duration=0.8)
            audio = recognizer.listen(source)

        try:
            text = recognizer.recognize_google(audio).lower().strip()
            print(f"🎤 You said: {text}")
            if WAKE_WORD in text:
                speak("Bolaa... I am now active.")
                break
        except sr.UnknownValueError:
            print("❌ Could not understand audio")
        except sr.RequestError as e:
            print("⚠ Speech Recognition service error:", e)

    # Continuous command mode
    while True:
        with sr.Microphone() as source:
            print("🎧 Listening for your command...")
            recognizer.adjust_for_ambient_noise(source, duration=0.8)
            audio = recognizer.listen(source)

        try:
            command_text = recognizer.recognize_google(audio)
            print(f"✅ Command: {command_text}")
            if not processedCommand(command_text):
                break
        except sr.UnknownValueError:
            speak("Sorry, I did not understand that.")
        except sr.RequestError as e:
            print("⚠ Speech Recognition service error:", e)
