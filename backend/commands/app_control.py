import os
import shutil
import subprocess


class AppControl:
    """Manage approved Windows applications with permission checks."""

    def __init__(self):
        self.applications = {}
        self.pending_application = None

        # Built-in Windows applications
        self.add_app(
            ["notepad", "note", "notes"],
            ["notepad.exe"]
        )

        self.add_app(
            ["calculator", "calc"],
            ["calc.exe"]
        )

        self.add_app(
            ["file explorer", "explorer"],
            ["explorer.exe"]
        )

        self.add_app(["paint"], ["mspaint.exe"])

        self.add_app(
            ["command prompt", "cmd"],
            ["cmd.exe"]
        )

        self.add_app(
            [
                "powershell",
                "power shell",
                "windows powershell",
                "windows power shell",
                "powers",
            ],
            ["powershell.exe"]
        )

        self.add_app(
            ["task manager"],
            ["taskmgr.exe"]
        )

        # Windows Settings
        self.applications["settings"] = (
            "uri",
            "ms-settings:"
        )

        self.applications["windows settings"] = (
            "uri",
            "ms-settings:"
        )

        # Microsoft Edge
        edge_paths = [
            os.path.expandvars(
                r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
            ),
            os.path.expandvars(
                r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
            ),
            os.path.expandvars(
                r"%LocalAppData%\Microsoft\Edge\Application\msedge.exe"
            ),
        ]

        self.add_installed_app(
            ["microsoft edge", "edge"],
            edge_paths
        )

        # Google Chrome
        chrome_paths = [
            os.path.expandvars(
                r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"
            ),
            os.path.expandvars(
                r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
            ),
            os.path.expandvars(
                r"%LocalAppData%\Google\Chrome\Application\chrome.exe"
            ),
        ]

        self.add_installed_app(
            ["chrome", "google chrome"],
            chrome_paths
        )

        # Visual Studio Code
        vscode_paths = [
            os.path.expandvars(
                r"%LocalAppData%\Programs\Microsoft VS Code\Code.exe"
            ),
            os.path.expandvars(
                r"%ProgramFiles%\Microsoft VS Code\Code.exe"
            ),
        ]

        self.add_installed_app(
            ["vs code", "visual studio code"],
            vscode_paths
        )

        # Microsoft Office
        office_base = os.path.expandvars(
            r"%ProgramFiles%\Microsoft Office\root\Office16"
        )

        office_base_x86 = os.path.expandvars(
            r"%ProgramFiles(x86)%\Microsoft Office\root\Office16"
        )

        for names, exe in [
            (["word", "microsoft word"], "WINWORD.EXE"),
            (["excel", "microsoft excel"], "EXCEL.EXE"),
            (
                ["powerpoint", "microsoft powerpoint"],
                "POWERPNT.EXE"
            ),
        ]:
            paths = [
                os.path.join(office_base, exe),
                os.path.join(office_base_x86, exe),
            ]

            self.add_installed_app(names, paths)

        # VLC Media Player
        self.add_installed_app(
            ["vlc", "vlc media player"],
            [
                os.path.expandvars(
                    r"%ProgramFiles%\VideoLAN\VLC\vlc.exe"
                ),
                os.path.expandvars(
                    r"%ProgramFiles(x86)%\VideoLAN\VLC\vlc.exe"
                ),
            ]
        )

        # Spotify
        self.add_installed_app(
            ["spotify"],
            [
                os.path.expandvars(
                    r"%AppData%\Spotify\Spotify.exe"
                ),
                os.path.expandvars(
                    r"%LocalAppData%\Microsoft\WindowsApps\Spotify.exe"
                ),
            ],
            uri="spotify:"
        )

        # WhatsApp
        self.add_installed_app(
            ["whatsapp", "whatsapp desktop"],
            [],
            uri="whatsapp:"
        )

        # Discord
        self.add_installed_app(
            ["discord"],
            [
                os.path.expandvars(
                    r"%LocalAppData%\Discord\Update.exe"
                )
            ],
            uri="discord:"
        )

        # Zoom
        self.add_installed_app(
            ["zoom", "zoom workplace"],
            [
                os.path.expandvars(
                    r"%AppData%\Zoom\bin\Zoom.exe"
                ),
                os.path.expandvars(
                    r"%ProgramFiles%\Zoom\bin\Zoom.exe"
                ),
            ],
            uri="zoommtg:"
        )

    def add_app(self, names, command):
        for name in names:
            self.applications[name] = (
                "command",
                command
            )

    def add_installed_app(self, names, paths, uri=None):
        command = None

        for path in paths:
            if os.path.isfile(path):
                command = ("command", [path])
                break

        if command is None:
            for path in paths:
                executable = os.path.basename(path)
                found = shutil.which(executable)

                if found:
                    command = ("command", [found])
                    break

        if command is None and uri:
            command = ("uri", uri)

        if command is not None:
            for name in names:
                self.applications[name] = command

    def open_application(self, app_name):
        """Ask permission before opening an approved application."""

        if not app_name:
            return False, "Please specify an application."

        app_name = app_name.lower().strip()

        if app_name not in self.applications:
            return False, (
                f"{app_name} is not in the approved application list."
            )

        self.pending_application = app_name

        return False, (
            f"Do you give me permission to open {app_name}?"
        )

    def confirm_pending_application(self, approved):
        """Open or cancel the application awaiting permission."""

        if self.pending_application is None:
            return False, (
                "There is no application waiting for permission."
            )

        app_name = self.pending_application
        self.pending_application = None

        if not approved:
            return False, (
                f"Opening {app_name} has been cancelled."
            )

        app_type, target = self.applications[app_name]

        try:
            if app_type == "uri":
                os.startfile(target)
            else:
                subprocess.Popen(target)

            return True, (
                f"Permission granted. Opening {app_name}."
            )

        except (OSError, subprocess.SubprocessError) as error:
            return False, (
                f"Could not open {app_name}: {error}"
            )


app_control = AppControl()


def open_application(app_name):
    return app_control.open_application(app_name)


def confirm_pending_application(approved):
    return app_control.confirm_pending_application(approved)
