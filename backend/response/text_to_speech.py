
import threading
import pyttsx3
import pythoncom

from config import ASSISTANT_NAME


class TextToSpeech:

    def __init__(self):
        self.speech_lock = threading.Lock()

    def speak_in_background(self, text):

        pythoncom.CoInitialize()

        try:
            with self.speech_lock:

                engine = pyttsx3.init("sapi5")

                engine.setProperty("rate", 175)
                engine.setProperty("volume", 1.0)

                engine.say(text)
                engine.runAndWait()
                engine.stop()

        except Exception as error:
            print("TTS ERROR:", error)

        finally:
            pythoncom.CoUninitialize()

    def speak(self, text):

        if not text or not text.strip():
            return

        print(f"{ASSISTANT_NAME}: {text}")

        speech_thread = threading.Thread(
            target=self.speak_in_background,
            args=(text,),
            daemon=True
        )

        speech_thread.start()

    def greet(self):

        self.speak(
            f"Hello! I am {ASSISTANT_NAME}. "
            "Your personal voice assistant is ready."
        )


parth_voice = TextToSpeech()


def speak(text):
    parth_voice.speak(text)


def greet():
    parth_voice.greet()
