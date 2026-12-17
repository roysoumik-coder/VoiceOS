
from pathlib import Path
import os
import subprocess


class FileControl:
    """Safely manage files and folders on Windows."""

    def create_file(self, file_path):
        """Create a new empty file."""

        try:
            path = Path(file_path).expanduser()

            if path.exists():
                return False, "File already exists."

            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()

            return True, f"File created: {path}"

        except (OSError, ValueError) as error:
            return False, f"Could not create file: {error}"

    def create_folder(self, folder_path):
        """Create a new folder."""

        try:
            path = Path(folder_path).expanduser()

            if path.exists():
                return False, "Folder already exists."

            path.mkdir(parents=True, exist_ok=False)

            return True, f"Folder created: {path}"

        except (OSError, ValueError) as error:
            return False, f"Could not create folder: {error}"

    def find_file(self, folder_path, file_name):
        """Search for a file by name inside a folder."""

        try:
            folder = Path(folder_path).expanduser()

            if not folder.is_dir():
                return False, "Folder does not exist."

            matches = []

            for path in folder.rglob(file_name):
                if path.is_file():
                    matches.append(str(path))

                    if len(matches) >= 50:
                        break

            if matches:
                return True, matches

            return False, "File not found."

        except (OSError, ValueError) as error:
            return False, f"Search failed: {error}"

    def open_file(self, file_path):
        """Open an existing file with its default Windows application."""

        try:
            path = Path(file_path).expanduser().resolve()

            if not path.is_file():
                return False, "File does not exist."

            os.startfile(str(path))

            return True, f"Opening file: {path}"

        except (OSError, ValueError) as error:
            return False, f"Could not open file: {error}"

    def list_files(self, folder_path):
        """List files and folders in a directory."""

        try:
            folder = Path(folder_path).expanduser()

            if not folder.is_dir():
                return False, "Folder does not exist."

            items = [
                item.name
                for item in folder.iterdir()
            ]

            return True, items

        except (OSError, ValueError) as error:
            return False, f"Could not list folder: {error}"


# Reusable file controller
file_control = FileControl()


def create_file(file_path):
    return file_control.create_file(file_path)


def create_folder(folder_path):
    return file_control.create_folder(folder_path)


def find_file(folder_path, file_name):
    return file_control.find_file(folder_path, file_name)


def open_file(file_path):
    return file_control.open_file(file_path)


def list_files(folder_path):
    return file_control.list_files(folder_path)
