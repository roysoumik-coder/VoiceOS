

import re


class EntityExtractor:
    """Extract useful information from recognized commands."""

    APPLICATION_ALIASES = {
        "note": "notepad",
        "notes": "notepad",
        "power shell": "powershell",
        "windows power shell": "powershell",
        "powers": "powershell",
        "google chrome": "google chrome",
        "chrome": "chrome",
        "microsoft edge": "microsoft edge",
        "edge": "edge",
        "calculator": "calculator",
        "calc": "calculator",
        "paint": "paint",
        "task manager": "task manager",
        "file explorer": "file explorer",
        "explorer": "explorer",
        "command prompt": "command prompt",
        "cmd": "cmd",
        "vs code": "vs code",
        "visual studio code": "visual studio code",
        "spotify": "spotify",
        "whatsapp": "whatsapp",
        "discord": "discord",
        "zoom": "zoom",
        "vlc": "vlc",
        "vlc media player": "vlc media player",
        "word": "word",
        "excel": "excel",
        "powerpoint": "powerpoint",
    }

    def extract_entities(self, text, intent=None):

        if not text:
            return {}

        text = text.lower().strip()
        entities = {}

        if intent == "open_application":

            match = re.search(
                r"(?:open|launch|start)\s+(.+)",
                text
            )

            if match:
                application = match.group(1).strip()
                # Normalize common speech recognition variations.
                application_aliases = {
                     "windows powers": "powershell",
                       "windows power": "powershell",
                       "power shell": "powershell",
                       "windows power shell": "powershell",
                        }

                application = application_aliases.get(
                application,
                application
             )

                application = re.sub(
                    r"\s+(for me|please)$",
                    "",
                    application
                ).strip()

                application = re.sub(
                    r"^(the)\s+",
                    "",
                    application
                ).strip()

                # Normalize recognized application names.
                application = self.APPLICATION_ALIASES.get(
                    application,
                    application
                )

                entities["application"] = application

        elif intent == "open_website":

            match = re.search(
                r"(?:open|launch|go to)\s+"
                r"(youtube|google|facebook|instagram|gmail|github)\b",
                text
            )

            if not match:
                match = re.search(
                    r"can you\s+(?:open|launch)\s+"
                    r"(youtube|google|facebook|instagram|gmail|github)\b",
                    text
                )

            if match:
                entities["website"] = match.group(1)

        elif intent == "web_search":

            match = re.search(
                r"(?:search for|search|google)\s+(.+)",
                text
            )

            if match:
                entities["query"] = match.group(1).strip()

        elif intent == "system_status":

            if "cpu" in text or "processor" in text:
                entities["component"] = "cpu"

            elif "ram" in text or "memory" in text:
                entities["component"] = "ram"

            else:
                entities["component"] = "all"

        return entities


entity_extractor = EntityExtractor()


def extract_entities(text, intent=None):
    return entity_extractor.extract_entities(text, intent)
