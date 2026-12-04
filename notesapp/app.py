"""Notes API built with Flask."""

import ipaddress
import os
import sqlite3
import subprocess

from flask import Flask, request
from markupsafe import escape

app = Flask(__name__)
DB_PATH = "notes.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, title TEXT)")
        conn.execute("DELETE FROM notes")
        conn.executemany(
            "INSERT INTO notes (title) VALUES (?)",
            [("Buy milk",), ("Call the bank",), ("Book dentist",)],
        )


@app.route("/hello")
def hello():
    name = request.args.get("name", "friend")
    return f"<h1>Hello {escape(name)}</h1>"


@app.route("/search")
def search():
    q = request.args.get("q", "")
    try:
        with get_db() as conn:
            rows = conn.execute(
                "SELECT title FROM notes WHERE title LIKE ?", (f"%{q}%",)
            ).fetchall()
        return {"results": [row["title"] for row in rows]}
    except sqlite3.Error:
        app.logger.exception("search failed")
        return {"error": "search failed"}, 500


@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    try:
        address = str(ipaddress.ip_address(host))
    except ValueError:
        return {"error": "host must be an IP address"}, 400
    result = subprocess.run(["ping", "-c", "1", address], capture_output=True, text=True)
    return {"output": result.stdout}


if __name__ == "__main__":
    init_db()
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
