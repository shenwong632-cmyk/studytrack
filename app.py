"""StudyTrack - a small full-stack study session tracker (Flask + SQLite)."""
import os
import sqlite3
from datetime import date, timedelta
from flask import Flask, jsonify, render_template, request, g

app = Flask(__name__)
app.config["DATABASE"] = os.environ.get("STUDYTRACK_DB", "studytrack.db")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute(
            """CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                minutes INTEGER NOT NULL CHECK (minutes > 0),
                day TEXT NOT NULL,
                note TEXT DEFAULT ''
            )"""
        )
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def calc_streak(days):
    """Count consecutive days with study, ending today (or yesterday)."""
    days = set(days)
    cur = date.today()
    if cur.isoformat() not in days:
        cur -= timedelta(days=1)
    streak = 0
    while cur.isoformat() in days:
        streak += 1
        cur -= timedelta(days=1)
    return streak


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/api/sessions")
def list_sessions():
    rows = get_db().execute("SELECT * FROM sessions ORDER BY day DESC, id DESC").fetchall()
    return jsonify([dict(r) for r in rows])


@app.post("/api/sessions")
def add_session():
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", "")).strip()
    try:
        minutes = int(data.get("minutes", 0))
    except (TypeError, ValueError):
        minutes = 0
    if not subject or minutes <= 0 or minutes > 1440:
        return jsonify(error="subject required and minutes must be 1-1440"), 400
    day = data.get("day") or date.today().isoformat()
    db = get_db()
    cur = db.execute(
        "INSERT INTO sessions (subject, minutes, day, note) VALUES (?, ?, ?, ?)",
        (subject, minutes, day, str(data.get("note", ""))[:200]),
    )
    db.commit()
    return jsonify(id=cur.lastrowid), 201


@app.put("/api/sessions/<int:sid>")
def update_session(sid):
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", "")).strip()
    try:
        minutes = int(data.get("minutes", 0))
    except (TypeError, ValueError):
        minutes = 0
    if not subject or minutes <= 0 or minutes > 1440:
        return jsonify(error="subject required and minutes must be 1-1440"), 400
    db = get_db()
    cur = db.execute(
        "UPDATE sessions SET subject = ?, minutes = ?, note = ? WHERE id = ?",
        (subject, minutes, str(data.get("note", ""))[:200], sid),
    )
    db.commit()
    if cur.rowcount == 0:
        return jsonify(error="session not found"), 404
    return jsonify(id=sid)


@app.delete("/api/sessions/<int:sid>")
def delete_session(sid):
    db = get_db()
    db.execute("DELETE FROM sessions WHERE id = ?", (sid,))
    db.commit()
    return "", 204


@app.get("/api/stats")
def stats():
    db = get_db()
    by_subject = db.execute(
        "SELECT subject, SUM(minutes) AS minutes FROM sessions GROUP BY subject ORDER BY minutes DESC"
    ).fetchall()
    by_day = db.execute(
        "SELECT day, SUM(minutes) AS minutes FROM sessions GROUP BY day ORDER BY day DESC LIMIT 7"
    ).fetchall()
    all_days = [r["day"] for r in db.execute("SELECT DISTINCT day FROM sessions")]
    total = db.execute("SELECT COALESCE(SUM(minutes), 0) AS t FROM sessions").fetchone()["t"]
    return jsonify(
        total_minutes=total,
        streak=calc_streak(all_days),
        by_subject=[dict(r) for r in by_subject],
        last_7_days=[dict(r) for r in reversed(by_day)],
    )


if __name__ == "__main__":
    app.run(debug=True)
