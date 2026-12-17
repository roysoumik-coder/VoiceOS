
import speech_recognition as sr


class Microphone:
    """Capture audio from the computer microphone."""

    def __init__(self, device_index=None):
        self.recognizer = sr.Recognizer()
        self.device_index = device_index

        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8

    def list_microphones(self):
        """Return all available microphone devices."""
        return sr.Microphone.list_microphone_names()

    def listen(self, timeout=None, phrase_time_limit=10):
        """Capture one spoken phrase."""

        try:
            with sr.Microphone(
                device_index=self.device_index
            ) as source:

                print("Parth is listening...")

                self.recognizer.adjust_for_ambient_noise(
                    source, duration=0.5
                )

                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )

                print("Audio captured successfully!")
                return audio

        except sr.WaitTimeoutError:
            print("No speech detected within the timeout.")
            return None

        except OSError as error:
            print(f"Microphone error: {error}")
            return None

        except Exception as error:
            print(f"Unexpected microphone error: {error}")
            return None


# Reusable microphone instance
microphone = Microphone()
