import os
import socket
import webbrowser
import subprocess
import sys
from pathlib import Path

PORT = 8080


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def ensure_folders():
    Path("data").mkdir(exist_ok=True)


def main():
    print("\n=== Staff Awareness App Launcher ===\n")

    ensure_folders()

    ip = get_local_ip()

    print("App will run on:")
    print(f"Local: http://127.0.0.1:{PORT}")
    print(f"Network: http://{ip}:{PORT}\n")

    print("Key pages:")
    print(f"Inbox:        http://{ip}:{PORT}/inbox")
    print(f"QR Challenge: http://{ip}:{PORT}/qr-challenge")
    print(f"Stats:        http://{ip}:{PORT}/stats\n")

    open_browser = input("Open app in browser? (y/n): ").strip().lower()
    if open_browser == "y":
        webbrowser.open(f"http://127.0.0.1:{PORT}")

    print("\nStarting server...\n")

    subprocess.run([sys.executable, "app.py"])


if __name__ == "__main__":
    main()
