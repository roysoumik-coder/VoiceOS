
from backend.speech.microphone import microphone
from backend.speech.speech_to_text import speech_to_text
from backend.response.text_to_speech import speak

print("Parth is ready!")

speak("Hello! I am Parth. Please say something.")

audio = microphone.listen(phrase_time_limit=8)

recognized_text = speech_to_text.recognize(
    audio,
    mode="online"
)

if recognized_text:
    speak(f"You said: {recognized_text}")
else:
    speak("Sorry, I could not understand you.")
