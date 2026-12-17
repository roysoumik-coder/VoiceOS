
from backend.nlp.intent_detector import detect_intent

commands = [
    "open Google Chrome",
    "open Chrome",
    "open Google",
    "open YouTube",
    "open Microsoft Edge",
    "open Notepad",
    "open Paint",
    "what time is it",
    "what is my RAM usage",
    "which application is using the most RAM",
    "good morning",
    "goodbye"
]

for command in commands:
    result = detect_intent(command)
    print(f"{command} -> {result['intent']}")
