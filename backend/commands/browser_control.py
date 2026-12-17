import webbrowser
from urllib.parse import quote_plus


class BrowserControl:
    """Control approved websites, YouTube and Google searches."""

    def __init__(self):
        self.websites = {
            "google": "https://www.google.com",
            "youtube": "https://www.youtube.com",
            "facebook": "https://www.facebook.com",
            "instagram": "https://www.instagram.com",
            "gmail": "https://mail.google.com",
            "github": "https://github.com",
        }

    def open_website(self, website_name):
        """Open an approved website."""

        if not website_name:
            return False, "Please specify a website."

        website_name = website_name.lower().strip()

        url = self.websites.get(website_name)

        if not url:
            return False, "This website is not in the approved list."

        try:
            webbrowser.open_new_tab(url)

            return True, f"Opening {website_name}."

        except Exception as error:
            return False, f"Could not open website: {error}"

    def search_google(self, query):
        """Search Google for the supplied query."""

        if not query or not query.strip():
            return False, "Please provide something to search."

        try:
            search_url = (
                "https://www.google.com/search?q="
                + quote_plus(query.strip())
            )

            webbrowser.open_new_tab(search_url)

            return True, f"Searching Google for {query}."

        except Exception as error:
            return False, f"Google search failed: {error}"

    def search_youtube(self, query):
        """Search YouTube for videos matching the supplied query."""

        if not query or not query.strip():
            return False, "Please tell me what video you want to find."

        try:
            search_url = (
                "https://www.youtube.com/results?search_query="
                + quote_plus(query.strip())
            )

            webbrowser.open_new_tab(search_url)

            return True, f"Searching YouTube for {query}."

        except Exception as error:
            return False, f"YouTube search failed: {error}"

    def search_website(self, website_name):
        """Search Google for a particular website."""

        if not website_name or not website_name.strip():
            return False, "Please tell me which website you want to find."

        try:
            query = f"{website_name.strip()} official website"

            search_url = (
                "https://www.google.com/search?q="
                + quote_plus(query)
            )

            webbrowser.open_new_tab(search_url)

            return True, f"Searching Google for the {website_name} website."

        except Exception as error:
            return False, f"Website search failed: {error}"


# Reusable browser controller
browser_control = BrowserControl()


def open_website(website_name):
    return browser_control.open_website(website_name)


def search_google(query):
    return browser_control.search_google(query)


def search_youtube(query):
    return browser_control.search_youtube(query)


def search_website(website_name):
    return browser_control.search_website(website_name)
