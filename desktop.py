
import webview
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
URL = "http://127.0.0.1:8501"

def start_server():

    return subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(PROJECT_DIR / "app.py"),
            "--server.headless=true",
            "--server.address=127.0.0.1",
            "--server.port=8501"
        ],
        cwd=str(PROJECT_DIR)
    )


def wait_for_server(process):

    for _ in range(60):

        if process.poll() is not None:
            raise RuntimeError("Streamlit server stopped.")

        try:
            with urllib.request.urlopen(
                URL + "/_stcore/health",
                timeout=1
            ) as response:

                if response.status == 200:
                    return

        except Exception:
            time.sleep(1)

    raise RuntimeError("Streamlit failed to start.")


if __name__ == "__main__":

    server = start_server()

    try:

        wait_for_server(server)

        webview.create_window(
            title="Nexus AI",
            url=URL,
            width=1400,
            height=850,
            min_size=(900, 600),
            background_color="#090D19"
        )

        webview.start()

    finally:

        if server.poll() is None:
            server.terminate()

            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
