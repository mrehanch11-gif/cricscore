"""Store application data in JSON files."""

import json
import os
import shutil


# Storage reads and writes data files in the project data folder.
class Storage:
    # The constructor finds the data folder and stores it privately.
    def __init__(self, data_folder=None):
        if data_folder is None:
            project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.__data_folder = os.path.join(project_folder, "data")
        else:
            self.__data_folder = os.path.abspath(data_folder)

    # This property gives read-only access to the private data folder.
    @property
    def data_folder(self):
        return self.__data_folder

    # This method loads JSON data or returns an empty list if loading fails.
    def load(self, filename):
        path = os.path.join(self.data_folder, filename)
        try:
            with open(path, "r", encoding="utf-8") as file:
                return json.load(file)
        except json.JSONDecodeError:
            broken_path = os.path.splitext(path)[0] + ".broken.json"
            try:
                shutil.copy2(path, broken_path)
            except OSError:
                pass
            return []
        except OSError:
            return []

    # This method creates the data folder and saves JSON data to a file.
    def save(self, filename, data):
        os.makedirs(self.data_folder, exist_ok=True)
        path = os.path.join(self.data_folder, filename)
        temporary_path = path + ".tmp"
        with open(temporary_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
        os.replace(temporary_path, path)
