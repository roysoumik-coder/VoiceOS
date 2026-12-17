
import speech_recognition as sr

from pathlib import Path


class SpeechToText:
    """Convert microphone audio into readable text."""

    def __init__(self):
        self.recognizer = sr.Recognizer()

        # Location of the offline Vosk language model
        self.vosk_model_path = (
            Path(__file__).resolve().parents[2]
            / "models"
            / "vosk-model-small-en-us-0.15"
        )

        self.vosk_model = None

    def recognize_online(self, audio):
        """Recognize speech using Google Speech Recognition."""

        try:
            text = self.recognizer.recognize_google(
                audio,
                language="en-IN"
            )

            print("Recognized (Online):", text)
            return text

        except sr.UnknownValueError:
            print("Sorry, I could not understand the audio.")
            return None

        except sr.RequestError as error:
            print("Online recognition error:", error)
            return None

    def recognize_offline(self, audio):
        """Recognize speech using the offline Vosk engine."""

        try:
            from vosk import Model

            if not self.vosk_model_path.exists():
                print("Vosk language model not found.")
                print("Please download the model first.")
                return None

            if self.vosk_model is None:
                self.vosk_model = Model(
                    str(self.vosk_model_path)
                )

            text = self.recognizer.recognize_vosk(
                audio,
                model=self.vosk_model
            )

            import json

            result = json.loads(text)
            recognized_text = result.get("text", "").strip()

            if recognized_text:
                print("Recognized (Offline):", recognized_text)
                return recognized_text

            print("No speech recognized.")
            return None

        except Exception as error:
            print("Offline recognition error:", error)
            return None

    def recognize(self, audio, mode="online"):
        """Select online or offline recognition."""

        if audio is None:
            print("No audio received.")
            return None

        if mode == "online":
            return self.recognize_online(audio)

        elif mode == "offline":
            return self.recognize_offline(audio)

        else:
            print("Invalid recognition mode.")
            return None


# Reusable speech recognition instance
speech_to_text = SpeechToText()


def recognize_speech(audio, mode="online"):
    return speech_to_text.recognize(audio, mode)
