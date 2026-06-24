#!/usr/bin/env python3
"""
Run this ONCE on your Ubuntu VM to generate the QR codes.
Usage:  python3 generate_qr.py 192.168.64.10
"""
import sys, subprocess

subprocess.run(["pip3", "install", "qrcode[pil]", "--break-system-packages", "-q"])
import qrcode

ip = sys.argv[1] if len(sys.argv) > 1 else "192.168.64.10"

img1 = qrcode.make(f"http://{ip}:8080/event-info")
img1.save("static/qr_event_info.png")

img2 = qrcode.make(f"http://{ip}:8080/quick-access")
img2.save("static/qr_quick_access.png")

print(f"✅ QR codes generated for IP: {ip}")
print(f"   static/qr_event_info.png  -> http://{ip}:8080/event-info")
print(f"   static/qr_quick_access.png -> http://{ip}:8080/quick-access")
