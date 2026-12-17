
from datetime import datetime


class ContextManager:
    """Maintain conversation history and context."""
 
    def __init__(self, max_history=10):
        self.history = []
        self.max_history = max_history
        self.last_intent = None
        self.last_entities = {}

    def add_interaction(self, user_text, intent, entities=None):
        """Save one user interaction."""

        interaction = {
            "timestamp": datetime.now().isoformat(
                timespec="seconds"
            ),
            "user": user_text,
            "intent": intent,
            "entities": entities or {},
        }

        self.history.append(interaction)

        self.last_intent = intent
        self.last_entities = entities or {}

        # Keep only the most recent interactions.
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def get_history(self):
        """Return conversation history."""
        return self.history.copy()

    def get_last_interaction(self):
        """Return the most recent interaction."""

        if not self.history:
            return None

        return self.history[-1].copy()

    def get_context(self):
        """Return the latest intent and entities."""

        return {
            "last_intent": self.last_intent,
            "last_entities": self.last_entities.copy(),
        }

    def clear_history(self):
        """Clear stored conversation history."""

        self.history.clear()
        self.last_intent = None
        self.last_entities = {}


# Reusable context manager
context_manager = ContextManager()


def add_interaction(user_text, intent, entities=None):
    context_manager.add_interaction(
        user_text, intent, entities
    )


def get_history():
    return context_manager.get_history()


def get_context():
    return context_manager.get_context()
