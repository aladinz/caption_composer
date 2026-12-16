import os
import subprocess
import sys
import time
import traceback
import urllib.request
import webbrowser


PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
APP_FILE = os.path.join(PROJECT_ROOT, "app.py")
ERROR_LOG = os.path.join(PROJECT_ROOT, "launch-error.log")


def main():
    os.chdir(PROJECT_ROOT)
    server = subprocess.Popen(
        [sys.executable, APP_FILE],
        cwd=PROJECT_ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )

    for _ in range(60):
        if server.poll() is not None:
            raise RuntimeError(
                "Caption Composer server stopped before it became ready "
                f"(exit code {server.returncode})."
            )

        try:
            with urllib.request.urlopen(
                "http://127.0.0.1:5000/api/health", timeout=1
            ) as response:
                if response.status == 200:
                    webbrowser.open("http://127.0.0.1:5000")
                    server.wait()
                    return
        except Exception:
            time.sleep(0.5)

    server.terminate()
    raise TimeoutError("Caption Composer did not become ready within 30 seconds.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(ERROR_LOG, "w", encoding="utf-8") as log:
            log.write(traceback.format_exc())
