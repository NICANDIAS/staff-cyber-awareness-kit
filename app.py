from flask import Flask, render_template, redirect, url_for, request
import sqlite3
from pathlib import Path

app = Flask(__name__)

DB_PATH = Path("data/awareness.db")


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

    pages = [
        ("resource-centre", 0),
        ("staff-updates", 0),
        ("event-info", 0),
        ("quick-access", 0)
    ]

    for page_name, count in pages:
        conn.execute("""
            INSERT OR IGNORE INTO click_counts (page_name, count)
            VALUES (?, ?)
        """, (page_name, count))

    conn.commit()
    conn.close()


def increment_count(page_name: str):
    conn = get_db_connection()
    conn.execute("""
        UPDATE click_counts
        SET count = count + 1
        WHERE page_name = ?
    """, (page_name,))
    conn.commit()
    conn.close()


def get_count(page_name: str) -> int:
    conn = get_db_connection()
    row = conn.execute("""
        SELECT count FROM click_counts
        WHERE page_name = ?
    """, (page_name,)).fetchone()
    conn.close()
    return row["count"] if row else 0


def reset_counts():
    conn = get_db_connection()
    conn.execute("UPDATE click_counts SET count = 0")
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/inbox")
def inbox():
    return render_template("inbox.html")


@app.route("/mail-1")
def mail_1():
    return render_template("mail_1.html")


@app.route("/mail-2")
def mail_2():
    return render_template("mail_2.html")


@app.route("/resource-centre")
def resource_centre():
    increment_count("resource-centre")
    return render_template("resource_centre.html")


@app.route("/staff-updates")
def staff_updates():
    increment_count("staff-updates")
    return render_template("staff_updates.html")


@app.route("/qr-challenge")
def qr_challenge():
    return render_template("qr_challenge.html")


@app.route("/event-info")
def event_info():
    increment_count("event-info")
    return render_template("event_info.html")


@app.route("/quick-access")
def quick_access():
    increment_count("quick-access")
    return render_template("quick_access.html")


@app.route("/stats")
def stats():
    safe_mail_count = get_count("resource-centre")
    awareness_mail_count = get_count("staff-updates")
    safe_qr_count = get_count("event-info")
    awareness_qr_count = get_count("quick-access")

    return render_template(
        "stats.html",
        safe_mail_count=safe_mail_count,
        awareness_mail_count=awareness_mail_count,
        safe_qr_count=safe_qr_count,
        awareness_qr_count=awareness_qr_count
    )


@app.route("/reset", methods=["GET", "POST"])
def reset():
    if request.method == "POST":
        reset_counts()
        return redirect(url_for("stats"))
    return render_template("reset.html")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080, debug=True)
