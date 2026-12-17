import re
from datetime import datetime

from backend.nlp.intent_detector import detect_intent
from backend.nlp.entity_extractor import extract_entities
from backend.nlp.context_manager import add_interaction

from backend.commands.app_control import (
    open_application,
    confirm_pending_application,
)

from backend.commands.browser_control import (
    open_website,
    search_google,
    search_youtube,
    search_website,
)

from backend.commands.system_control import (
    get_cpu_usage,
    get_ram_usage,
    get_disk_usage,
    get_top_memory_processes,
    get_top_cpu_processes,
)

from backend.response.text_to_speech import speak
from backend.ai.ollama_client import parth_ai


class CommandRouter:
    """Understand speech, execute commands, and answer with local AI."""

    def __init__(self):
        self.awaiting_application_confirmation = False

    # --------------------------------------------------
    # BROWSER REQUEST DETECTION
    # --------------------------------------------------

    def detect_browser_request(self, text):
        """Detect YouTube searches, website searches and Google searches."""

        text = text.lower().strip()
        text = re.sub(r"[?.!,]+$", "", text)

        # YouTube search commands
        youtube_patterns = [
            r"play\s+(.+)",
            r"search youtube for\s+(.+)",
            r"search youtube\s+(.+)",
            r"find (?:a )?videos? about\s+(.+)",
            r"find (?:a )?videos? on\s+(.+)",
        ]

        for pattern in youtube_patterns:
            match = re.match(pattern, text)

            if match:
                query = match.group(1).strip()

                query = re.sub(r"\s+on youtube$", "", query)
                query = re.sub(r"\s+on yt$", "", query)
                query = re.sub(r"\s+please$", "", query)

                if query:
                    return "youtube_search", query

        # Official website search commands
        website_patterns = [
            r"(?:find|search for)\s+(?:the\s+)?(?:official\s+)?website\s+of\s+(.+)",
            r"open\s+(?:the\s+)?(?:official\s+)?(.+?)\s+website",
            r"find\s+(?:the\s+)?(.+?)\s+website",
            r"search google for\s+(?:the\s+)?(?:official\s+)?website\s+of\s+(.+)",
        ]

        for pattern in website_patterns:
            match = re.match(pattern, text)

            if match:
                website = match.group(1).strip()
                website = re.sub(r"\s+please$", "", website)

                if website:
                    return "website_search", website

        # Normal Google search commands
        google_patterns = [
            r"search google for\s+(.+)",
            r"search for\s+(.+)",
            r"google\s+(.+)",
        ]

        for pattern in google_patterns:
            match = re.match(pattern, text)

            if match:
                query = match.group(1).strip()
                query = re.sub(r"\s+please$", "", query)

                if query:
                    return "google_search", query

        return None

    # --------------------------------------------------
    # MAIN COMMAND PROCESSOR
    # --------------------------------------------------

    def process_command(self, user_text, speak_response=True):
        """Process one recognized command or general question."""

        if not user_text or not user_text.strip():
            response = "I did not receive a command."

            if speak_response:
                speak(response)

            return response

        normalized_text = user_text.lower().strip()

        # Step 1: Handle pending application permission.
        if self.awaiting_application_confirmation:

            normalized_text = normalized_text.replace(
                "dont", "don't"
            )

            # Check negative answers before positive answers.
            no_match = re.search(
                r"\b(no|nope|nah|cancel|don't|do not|"
                r"i don't|i do not|i refuse)\b",
                normalized_text
            )

            yes_match = re.search(
                r"\b(yes|yeah|yep|sure|okay|ok|confirm|"
                r"go ahead|i give you|i grant you|"
                r"give you|grant you)\b",
                normalized_text
            )

            if no_match:
                success, result = confirm_pending_application(False)

                self.awaiting_application_confirmation = False

                add_interaction(
                    user_text,
                    "application_cancellation",
                    {}
                )

                if speak_response:
                    speak(result)

                return result

            elif yes_match:
                success, result = confirm_pending_application(True)

                self.awaiting_application_confirmation = False

                add_interaction(
                    user_text,
                    "application_confirmation",
                    {}
                )

                if speak_response:
                    speak(result)

                return result

            else:
                response = (
                    "I did not understand. "
                    "Please say yes to allow or no to cancel."
                )

                if speak_response:
                    speak(response)

                return response

        # Step 2: Detect browser requests.
        browser_request = self.detect_browser_request(
            normalized_text
        )

        if browser_request:
            intent, query = browser_request

            if intent == "youtube_search":
                result = search_youtube(query)

            elif intent == "website_search":
                result = search_website(query)

            elif intent == "google_search":
                result = search_google(query)

            else:
                result = "I could not process that browser request."

            # Support either (success, message) or plain string returns.
            if isinstance(result, tuple):
                success, response = result
            else:
                response = result

            add_interaction(
                user_text,
                intent,
                {"query": query}
            )

            if speak_response:
                speak(response)

            return response

        # Step 3: Detect normal intent.
        intent_result = detect_intent(user_text)

        intent = intent_result["intent"]
        normalized_text = intent_result["text"]

        # Step 4: Extract information.
        entities = extract_entities(normalized_text, intent)

        # Step 5: Save interaction.
        add_interaction(
            user_text,
            intent,
            entities
        )

        # Step 6: Execute the command or ask Parth's AI.
        response = self.execute_command(
            intent,
            normalized_text,
            entities
        )

        # Step 7: Speak only when requested.
        if speak_response:
            speak(response)

        return response

    # --------------------------------------------------
    # COMMAND EXECUTION
    # --------------------------------------------------

    def execute_command(self, intent, text, entities):
        """Execute recognized commands or forward questions to Ollama."""

        # Greeting
        if intent == "greeting":
            return "Hello! I am Parth. How can I help you?"

        # Open application with permission.
        elif intent == "open_application":

            application = entities.get("application")

            if not application:
                return "Please tell me which application to open."

            success, message = open_application(application)

            if "Do you give me permission" in message:
                self.awaiting_application_confirmation = True

            return message

        # Open website
        elif intent == "open_website":

            website = entities.get("website")

            if not website:
                return "Please specify a website."

            success, message = open_website(website)

            return message

        # Google search
        elif intent == "web_search":

            query = entities.get("query")

            if not query:
                return "Please tell me what to search for."

            success, message = search_google(query)

            return message

        # Current time
        elif intent == "get_time":

            current_time = datetime.now().strftime("%I:%M %p")

            return f"The current time is {current_time}."

        # Current date
        elif intent == "get_date":

            current_date = datetime.now().strftime("%A, %d %B %Y")

            return f"Today is {current_date}."

        # Top RAM-consuming processes
        elif intent == "top_memory_processes":

            processes = get_top_memory_processes(limit=5)

            if not processes:
                return "I could not retrieve running process information."

            response = "The top five RAM-consuming processes are: "

            for index, process in enumerate(processes, start=1):

                response += (
                    f"Number {index}: {process['name']}, "
                    f"using {process['memory_mb']} megabytes of RAM. "
                )

            return response

        # Top CPU-consuming processes
        elif intent == "top_cpu_processes":

            processes = get_top_cpu_processes(limit=5)

            if not processes:
                return "I could not retrieve CPU process information."

            response = "The top five CPU-consuming processes are: "

            for index, process in enumerate(processes, start=1):

                response += (
                    f"Number {index}: {process['name']}, "
                    f"using {process['cpu_percent']} percent CPU. "
                )

            return response

        # System status
        elif intent == "system_status":

            component = entities.get("component", "all")

            if component == "cpu":

                cpu = get_cpu_usage()

                return f"Your CPU usage is {cpu} percent."

            elif component == "ram":

                ram = get_ram_usage()

                return (
                    f"Your RAM usage is {ram['percent']} percent. "
                    f"{ram['used_gb']} gigabytes used out of "
                    f"{ram['total_gb']} gigabytes."
                )

            else:

                cpu = get_cpu_usage()
                ram = get_ram_usage()
                disk = get_disk_usage()

                return (
                    f"System status: CPU usage is {cpu} percent. "
                    f"RAM usage is {ram['percent']} percent. "
                    f"Disk usage is {disk['percent']} percent."
                )

        # Exit assistant
        elif intent == "exit_assistant":

            return (
                "Goodbye! It was nice talking with you. "
                "Call me whenever you need help. "
                "Have a wonderful day!"
            )

        # General questions go to local Ollama AI.
        else:

            return parth_ai.chat(text)


# --------------------------------------------------
# REUSABLE COMMAND ROUTER
# --------------------------------------------------

command_router = CommandRouter()


def process_command(user_text, speak_response=True):
    """Public function used by VoiceOS."""

    return command_router.process_command(
        user_text,
        speak_response
    )
