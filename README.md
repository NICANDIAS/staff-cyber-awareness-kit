# Staff Cyber Awareness App — Dudley College

## Setup on Ubuntu VM

```bash
pip3 install flask --break-system-packages

# Fix your VM network first (see below), then:
python3 generate_qr.py YOUR_HOME_NETWORK_IP

rm -f awareness.db
python3 app.py
```

## Fixing the QR code phone issue (UTM/QEMU)

Your VM is on 192.168.64.x — a virtual network phones cannot reach.

1. Shut down the VM
2. In UTM, go to VM Settings → Network
3. Change mode from **Shared Network** to **Bridged**
4. Select your Mac's WiFi adapter (e.g. en0)
5. Start the VM again
6. Run `ip a` — you should now see a 192.168.1.x or similar address
7. Regenerate QR codes: `python3 generate_qr.py 192.168.1.X`

## Have I Been Pwned API key (Activity 4)

HIBP v3 requires a free API key for the breachedaccount endpoint.

1. Go to https://haveibeenpwned.com/API/Key
2. Get a free key (takes ~1 min)
3. Open app.py and find this line:
   `"hibp-api-key": ""`
4. Replace the empty string with your key:
   `"hibp-api-key": "your-key-here"`
5. Restart the app

Without the key, Activity 4 still works — staff see an explanation
page and can check manually at haveibeenpwned.com.

## Activities

| # | Route | Activity |
|---|-------|---------|
| 1 | /inbox | Email phishing challenge |
| 2 | /qr-challenge | QR code challenge |
| 3 | /password-challenge | Password strength quiz |
| 4 | /breach-check | Have I Been Pwned check |
| - | /stats | Trainer stats dashboard |
| - | /reset | Reset all counts |
