from flask import Flask, render_template, redirect, url_for, request, jsonify, session
import sqlite3, urllib.request, urllib.parse, json, os
from pathlib import Path
from functools import wraps

app = Flask(__name__)
app.secret_key = os.urandom(24)

DB_PATH = Path("awareness.db")
TRAINER_PIN = "1234567890"

# ── Trainer auth ─────────────────────────────────────────────

def trainer_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("trainer"):
            return redirect(url_for("trainer_login", next=request.path))
        return f(*args, **kwargs)
    return decorated

# ── DB helpers ───────────────────────────────────────────────

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS click_counts (
            page_name TEXT PRIMARY KEY,
            count INTEGER NOT NULL DEFAULT 0
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS session_control (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)
    for page in ["resource-centre","staff-updates","event-info","quick-access","password-challenge","breach-check"]:
        conn.execute("INSERT OR IGNORE INTO click_counts (page_name, count) VALUES (?, 0)", (page,))
    # Default: only activity 1 unlocked
    conn.execute("INSERT OR IGNORE INTO session_control (key, value) VALUES ('active_activity', '1')")
    conn.commit()
    conn.close()

def increment_count(page_name):
    conn = get_db_connection()
    conn.execute("UPDATE click_counts SET count = count + 1 WHERE page_name = ?", (page_name,))
    conn.commit()
    conn.close()

def get_count(page_name):
    conn = get_db_connection()
    row = conn.execute("SELECT count FROM click_counts WHERE page_name = ?", (page_name,)).fetchone()
    conn.close()
    return row["count"] if row else 0

def reset_counts():
    conn = get_db_connection()
    conn.execute("UPDATE click_counts SET count = 0")
    conn.commit()
    conn.close()

def get_active_activity():
    conn = get_db_connection()
    row = conn.execute("SELECT value FROM session_control WHERE key='active_activity'").fetchone()
    conn.close()
    return int(row["value"]) if row else 1

def set_active_activity(n):
    conn = get_db_connection()
    conn.execute("UPDATE session_control SET value=? WHERE key='active_activity'", (str(n),))
    conn.commit()
    conn.close()

# ── Locked page helper ───────────────────────────────────────

def locked_page(activity_number):
    return render_template("locked.html", activity_number=activity_number)

# ── Email data ───────────────────────────────────────────────

EMAIL_BODY = """
<p>Dear Colleague,</p>
<p>I hope this message finds you well. I am writing to let you know that the staff timetables for the <strong>2025/26 academic session</strong> have now been published on the staff portal.</p>
<p>Please take a moment to log in and review your allocated teaching groups, room assignments, and session times. If you notice any conflicts or discrepancies, you will need to raise these with your line manager <strong>by Friday 20th June</strong> to allow time for adjustments before the new term begins.</p>
<p>To access your timetable:</p>
<ol>
    <li>Log in to the staff portal using your college credentials</li>
    <li>Navigate to <strong>My Timetable</strong> under the <em>Academic Planning</em> section</li>
    <li>Review your schedule and confirm your availability</li>
</ol>
<p>If you have any questions or encounter any issues, please contact the Curriculum team or the IT Helpdesk.</p>
<p>Kind regards,<br>
<strong>Sian Taylor</strong><br>
Curriculum Manager<br>
Dudley College of Technology<br>
<em>s.taylor@dudleycol.ac.uk</em></p>
"""

EMAILS = {
    "1": {
        "subject":      "2025/26 Timetable Now Available – Action Required",
        "sender_name":  "Sian Taylor – Curriculum Manager",
        "sender_email": "s.taylor@dudleycol.ac.uk",
        "reply_to":     "s.taylor@dudleycol.ac.uk",
        "recipient":    "Teaching Staff <staff@dudleycol.ac.uk>",
        "sent_date":    "Monday 9 June 2025, 08:47",
        "body":         EMAIL_BODY,
        "safe_url":     "/resource-centre?correct=1",
        "phish_url":    "/resource-centre?correct=0",
    },
    "2": {
        "subject":      "2025/26 Timetable Now Available – Action Required",
        "sender_name":  "Sian Taylor – Curriculum Manager",
        "sender_email": "s.taylor@dudle\u0443col.ac.uk",
        "reply_to":     "noreply@staffportal-dc.net",
        "recipient":    "Teaching Staff <staff@dudleycol.ac.uk>",
        "sent_date":    "Monday 9 June 2025, 08:51",
        "body":         EMAIL_BODY,
        "safe_url":     "/staff-updates?correct=0",
        "phish_url":    "/staff-updates?correct=1",
    },
}

# ── Public routes ────────────────────────────────────────────

@app.route("/")
def home():
    active = get_active_activity()
    return render_template("home.html", active=active)

@app.route("/inbox")
def inbox():
    if get_active_activity() < 1:
        return locked_page(1)
    return render_template("inbox.html")

@app.route("/email/<email_id>")
def email_view(email_id):
    if get_active_activity() < 1:
        return locked_page(1)
    email = EMAILS.get(email_id)
    if not email:
        return redirect(url_for("inbox"))
    return render_template("email_view.html", **email)

@app.route("/resource-centre")
def resource_centre():
    increment_count("resource-centre")
    return render_template("resource_centre.html", correct=request.args.get("correct","1"))

@app.route("/staff-updates")
def staff_updates():
    increment_count("staff-updates")
    return render_template("staff_updates.html", correct=request.args.get("correct","1"))

@app.route("/qr-challenge")
def qr_challenge():
    if get_active_activity() < 2:
        return locked_page(2)
    return render_template("qr_challenge.html")

@app.route("/event-info")
def event_info():
    increment_count("event-info")
    return render_template("event_info.html")

@app.route("/quick-access")
def quick_access():
    increment_count("quick-access")
    return render_template("quick_access.html")

@app.route("/password-challenge")
def password_challenge():
    if get_active_activity() < 3:
        return locked_page(3)
    increment_count("password-challenge")
    return render_template("password_challenge.html")

@app.route("/breach-check")
def breach_check():
    if get_active_activity() < 4:
        return locked_page(4)
    increment_count("breach-check")
    return render_template("breach_check.html")

@app.route("/api/breach-check")
def api_breach_check():
    email = request.args.get("email", "").strip()
    if not email or "@" not in email:
        return jsonify({"error": "Invalid email address"})
    try:
        encoded = urllib.parse.quote(email)
        url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{encoded}?truncateResponse=false"
        req = urllib.request.Request(url, headers={
            "User-Agent": "StaffAwarenessApp-DudleyCollege",
            "hibp-api-key": ""
        })
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read())
            return jsonify({"breaches": data})
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return jsonify({"breaches": []})
        if e.code == 401:
            return jsonify({"error": "API key required. See README."})
        return jsonify({"error": f"HIBP error: {e.code}"})
    except Exception as ex:
        return jsonify({"error": str(ex)})

# ── Trainer routes ───────────────────────────────────────────

@app.route("/trainer", methods=["GET","POST"])
def trainer_login():
    error = False
    if request.method == "POST":
        if request.form.get("pin") == TRAINER_PIN:
            session["trainer"] = True
            return redirect(url_for("trainer_dashboard"))
        error = True
    return render_template("trainer_login.html", error=error)

@app.route("/trainer/logout")
def trainer_logout():
    session.pop("trainer", None)
    return redirect(url_for("home"))

@app.route("/trainer/dashboard")
@trainer_required
def trainer_dashboard():
    active = get_active_activity()
    return render_template("trainer_dashboard.html",
        active=active,
        safe_mail_count=get_count("resource-centre"),
        awareness_mail_count=get_count("staff-updates"),
        safe_qr_count=get_count("event-info"),
        awareness_qr_count=get_count("quick-access"),
        password_count=get_count("password-challenge"),
        breach_count=get_count("breach-check")
    )

@app.route("/trainer/unlock/<int:n>", methods=["POST"])
@trainer_required
def unlock_activity(n):
    if 1 <= n <= 4:
        set_active_activity(n)
    return redirect(url_for("trainer_dashboard"))

@app.route("/trainer/reset", methods=["POST"])
@trainer_required
def reset():
    reset_counts()
    set_active_activity(1)
    return redirect(url_for("trainer_dashboard"))

# Keep /stats redirecting to trainer dashboard for convenience
@app.route("/stats")
@trainer_required
def stats():
    return redirect(url_for("trainer_dashboard"))

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080, debug=True)
