
import json
import urllib.request
import urllib.error

from config import ASSISTANT_NAME


class OllamaClient:

    def __init__(self):
        self.api_url = "http://localhost:11434/api/chat"
        self.model = "qwen2.5:3b"

        self.system_prompt = f"""
You are {ASSISTANT_NAME}, a friendly personal AI
assistant inside the VoiceOS Windows application.

Your responsibilities:
1. Answer questions naturally and intelligently.
2. Explain technical topics in simple language.
3. Be friendly, polite and helpful.
4. Keep answers concise because your responses
   will be converted into speech.
5. Remember the conversation context provided
   in the message history.
6. Never claim that you performed a computer
   action unless VoiceOS actually performed it.

Your name is {ASSISTANT_NAME}.
Your application is VoiceOS.
"""

        self.conversation_history = []

    def chat(self, user_message):

        if not user_message or not user_message.strip():
            return "Please tell me what you need help with."

        self.conversation_history.append({
            "role": "user",
            "content": user_message.strip()
        })

        messages = [
            {
                "role": "system",
                "content": self.system_prompt
            }
        ] + self.conversation_history[-20:]

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }

        try:
            data = json.dumps(payload).encode("utf-8")

            request = urllib.request.Request(
                self.api_url,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(
                request,
                timeout=120
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            assistant_reply = result["message"]["content"].strip()

            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_reply
            })

            return assistant_reply

        except urllib.error.URLError as error:
            print("Ollama connection error:", error)
            return (
                "I cannot connect to my local AI brain. "
                "Please check whether Ollama is running."
            )

        except Exception as error:
            print("AI error:", error)
            return "Sorry, I encountered an error while thinking."

    def reset_memory(self):
        self.conversation_history.clear()


# Create one shared Parth AI instance
parth_ai = OllamaClient()
