import re

class IntentDetector:
    """Identify the user's intention from recognized speech."""

    def __init__(self):

        self.intent_patterns = {

            "greeting": [
                r"\bhello\b",
                r"\bhi\b",
                r"\bhey\b",
                r"\bgood morning\b",
                r"\bgood afternoon\b",
                r"\bgood evening\b",
            ],

            "get_time": [
                r"\bwhat time is it\b",
                r"\bwhat time it is\b",
                r"\btell me the time\b",
                r"\bcurrent time\b",
                r"\bwhat is the current time\b",
                r"\bcan you tell me (?:the )?time\b",
                r"\btell me what time it is\b",
            ],

            "get_date": [
                r"\bwhat is the date\b",
                r"\btell me today's date\b",
                r"\bwhat day is it\b",
                r"\bwhat is today's date\b",
            ],

            "top_memory_processes": [
                r"\b(which|what) (application|app|process) .* (uses|using|consumes|consuming) .* (ram|memory)\b",
                r"\b(show|list|get).*\b(top|five|5).*\b(memory|ram).*\b(process|processes|application|applications|app|apps)\b",
                r"\b(top|highest|most).*\b(memory|ram).*\b(process|processes|application|applications|app|apps)\b",
            ],

            "top_cpu_processes": [
                r"\b(which|what) (application|app|process) .* (uses|using|consumes|consuming) .* cpu\b",
                r"\b(which|what) .* (process|application|app) .* (uses|using|consumes|consuming) .* cpu\b",
                r"\b(which|what) .* (process|application|app) .* cpu\b",
                r"\b(show|list|get).*\b(top|five|5).*\bcpu.*\b(process|processes|application|applications|app|apps)\b",
                r"\b(top|highest|most).*\bcpu.*\b(process|processes|application|applications|app|apps)\b",
            ],

            "system_status": [
                r"\bcheck system\b",
                r"\bsystem status\b",

                # RAM usage questions
                r"\b(?:what is|what's|tell me|show me|check|get) (?:my )?(?:ram|memory) usage\b",
                r"\bwhat is my (?:ram|memory) (?:uses|use)\b",
                r"\bcan you tell me (?:what is )?(?:my )?(?:ram|memory) (?:usage|uses|use)\b",
                r"\bhow much (?:ram|memory) (?:is )?(?:being )?used\b",
                r"\bhow much ram do i have\b",

                # CPU usage questions
                r"\b(?:check|show|get|tell me) (?:my )?(?:cpu|processor) usage\b",
                r"\bwhat is my cpu usage\b",

                # Disk usage questions
                r"\b(?:check|show|get|tell me) (?:my )?disk usage\b",

                # General system questions
                r"\b(?:check|show|get) system resources\b",
                r"\bhow is my computer performing\b",
                r"\bcheck system performance\b",
            ],

            "web_search": [
                r"\bsearch for\s+(.+)",
                r"\bgoogle\s+(.+)",
                r"\bsearch\s+(.+)",
            ],

            "exit_assistant": [
                r"\bexit\b",
                r"\bquit\b",
                r"\bstop listening\b",
                r"\b(?:ok(?:ay)?\s+)?stop\b",
                r"\bgood[\s-]?bye\b",
                r"\bbye\b",
            ],
        }

        # Website names supported by VoiceOS.
        self.websites = [
            "youtube",
            "google",
            "facebook",
            "instagram",
            "gmail",
            "github",
        ]

        # Browser and desktop application names.
        self.application_names = [
            "google chrome",
            "chrome",
            "microsoft edge",
            "edge",
            "vs code",
            "visual studio code",
        ]

    def detect_process_intent(self, text):
        """Detect CPU and RAM-consuming processes."""

        words = text.lower().strip()

        process_words = [
            "process",
            "processes",
            "application",
            "applications",
            "app",
            "apps",
        ]

        has_process = any(
            word in words.split()
            for word in process_words
        )

        if not has_process:
            return None

        if "cpu" in words or "processor" in words:
            return "top_cpu_processes"

        if "ram" in words or "memory" in words:
            return "top_memory_processes"

        return None

    def detect_open_intent(self, text):
        """Distinguish application commands from website commands."""

        match = re.match(
            r"^(?:please\s+)?(?:can you\s+)?"
            r"(?:open|launch|start|go to)\s+(.+)$",
            text
        )

        if not match:
            return None

        target = match.group(1).strip()

        # Remove polite endings.
        target = re.sub(
            r"\s+(please|for me)$",
            "",
            target
        ).strip()

        # Check browser applications FIRST.
        for app in self.application_names:

            if (
                target == app
                or target.startswith(app + " ")
            ):
                return "open_application"

        # Check supported websites.
        first_word = target.split()[0] if target else ""

        if first_word in self.websites:
            return "open_website"

        # Other open/launch/start commands are applications.
        if re.match(r"^(open|launch|start)\s+", text):
            return "open_application"

        return None

    def detect_intent(self, text):

        if not text or not text.strip():
            return {
                "intent": "unknown",
                "text": text,
            }

        normalized_text = text.lower().strip()

        # 1. Exit commands first.
        for pattern in self.intent_patterns["exit_assistant"]:

            if re.search(pattern, normalized_text):
                return {
                    "intent": "exit_assistant",
                    "text": normalized_text,
                }

        # 2. Application and website commands.
        open_intent = self.detect_open_intent(
            normalized_text
        )

        if open_intent:
            return {
                "intent": open_intent,
                "text": normalized_text,
            }

        # 3. CPU and RAM process detection.
        process_intent = self.detect_process_intent(
            normalized_text
        )

        if process_intent:
            return {
                "intent": process_intent,
                "text": normalized_text,
            }

        # 4. Check all remaining intents.
        for intent, patterns in self.intent_patterns.items():

            if intent in (
                "exit_assistant",
                "top_memory_processes",
                "top_cpu_processes",
            ):
                continue

            for pattern in patterns:

                if re.search(pattern, normalized_text):
                    return {
                        "intent": intent,
                        "text": normalized_text,
                    }

        # 5. Unmatched questions go to Ollama.
        return {
            "intent": "unknown",
            "text": normalized_text,
        }


# Create one shared detector.
intent_detector = IntentDetector()


def detect_intent(text):
    """Public function used by the command router."""

    return intent_detector.detect_intent(text)
