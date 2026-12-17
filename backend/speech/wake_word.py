
from backend.speech.microphone import microphone
from backend.speech.speech_to_text import speech_to_text
from backend.commands.command_router import process_command
from backend.response.text_to_speech import speak


class VoiceAssistant:
    """Connect Parth's microphone, speech recognition and commands."""

    def listen_once(self):
        """Listen to one command and process it."""

        speak("I am listening. Please give me a command.")

        audio = microphone.listen(phrase_time_limit=8)

        if audio is None:
            speak("I could not hear anything. Please try again.")
            return None

        recognized_text = speech_to_text.recognize(
            audio,
            mode="online"
        )

        if not recognized_text:
            speak("Sorry, I could not understand you.")
            return None

        print("You said:", recognized_text)

        result = process_command(recognized_text)

        return result

    def start(self):
        """Start continuous voice interaction."""

        speak("Hello! I am Parth. Voice control is ready.")

        while True:
            try:
                result = self.listen_once()

                if result:
                    print("Command completed:", result)

                    if "goodbye" in result.lower():
                        break

            except KeyboardInterrupt:
                speak("Voice control stopped.")
                break


# Reusable assistant instance
parth = VoiceAssistant()


def listen_once():
    return parth.listen_once()


def start_voice_assistant():
    parth.start()
