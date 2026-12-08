import json
import os
import sys

def get_file_path(filename):
    if getattr(sys, 'frozen', False):
        # Running as EXE
        base_path = os.path.dirname(sys.executable)
    else:
        # Running as Python script
        base_path = os.path.abspath(".")

    return os.path.join(base_path, filename)

FILE_NAME = get_file_path("port_names.json")


def load_names():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r") as f:
            return json.load(f)
    return {}


def save_names(data):
    with open(FILE_NAME, "w") as f:
        json.dump(data, f, indent=4)