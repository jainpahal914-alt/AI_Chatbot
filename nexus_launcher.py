
import subprocess
import ctypes
import time
import urllib.request
import shutil
from pathlib import Path

PROJECT_DIR = Path(r"D:\AI_Chatbot")

PYTHON = PROJECT_DIR / "venv" / "Scripts" / "python.exe"

LAUNCHER = PROJECT_DIR / "desktop.py"

OLLAMA_URL = "http://127.0.0.1:11434/api/tags"


def show_error(message):

    ctypes.windll.user32.MessageBoxW(
        None,
        message,
        "Nexus AI - Startup Error",
        0x10
    )


def check_ollama():

    try:

        with urllib.request.urlopen(
            OLLAMA_URL,
            timeout=2
        ) as response:

            return response.status == 200

    except Exception:

        return False


def start_ollama():

    if check_ollama():
        return

    ollama_path = shutil.which("ollama")

    if not ollama_path:

        raise RuntimeError(
            "Ollama is not installed or not in PATH."
        )

    subprocess.Popen(
        [ollama_path, "serve"],
        creationflags=subprocess.CREATE_NO_WINDOW,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    for _ in range(30):

        if check_ollama():
            return

        time.sleep(1)

    raise RuntimeError(
        "Ollama server failed to start."
    )


def main():

    try:

        if not PYTHON.exists():

            raise FileNotFoundError(
                "Python environment not found."
            )

        if not LAUNCHER.exists():

            raise FileNotFoundError(
                "Desktop launcher not found."
            )

        start_ollama()

        subprocess.Popen(
            [str(PYTHON), str(LAUNCHER)],
            cwd=str(PROJECT_DIR),
            creationflags=subprocess.CREATE_NO_WINDOW
        )

    except Exception as error:

        show_error(str(error))


if __name__ == "__main__":
    main()
