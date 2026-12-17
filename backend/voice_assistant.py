
from backend.speech.microphone import microphone
from backend.speech.speech_to_text import speech_to_text
from backend.commands.command_router import process_command
from backend.response.text_to_speech import speak


class VoiceAssistant:
    """Connect Parth's microphone, AI brain and voice response."""

    def listen_once(self):

        print("\nParth is listening...")

        audio = microphone.listen(
            timeout=5,
            phrase_time_limit=8
        )

        if audio is None:
            response = "I could not hear anything. Please try again."
            speak(response)
            return None

        recognized_text = speech_to_text.recognize(
            audio,
            mode="online"
        )

        if not recognized_text:
            response = "Sorry, I could not understand you."
            speak(response)
            return None

        print("You:", recognized_text)

        # The command router selects Windows commands or Ollama AI.
        # Speak the returned response through Parth's voice.
        response = process_command(
            recognized_text,
            speak_response=True
        )

        print("Parth:", response)

        return response

    def start(self):

        speak("Hello! I am Parth. Your AI brain is ready.")

        while True:

            try:
                result = self.listen_once()

                if result and "goodbye" in result.lower():
                    break

            except KeyboardInterrupt:
                speak("Voice control stopped.")
                break

            except Exception as error:
                print("Voice assistant error:", error)
                speak("Sorry, something went wrong. Please try again.")


parth = VoiceAssistant()


def listen_once():
    return parth.listen_once()


def start_voice_assistant():
    parth.start()

